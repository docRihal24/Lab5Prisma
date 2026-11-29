
"""
LAB 5 - Bibliographic Data Consolidation and Duplicate Detection

Databases:
- Scopus
- Web of Science

Input:
    data/raw/scopus_results.csv
    data/raw/wos_results.csv

Outputs:
    data/processed/combined_records.csv
    data/processed/duplicate_candidates.csv
    data/processed/duplicate_decisions_template.csv

This script does not automatically delete potential duplicates.
All candidate pairs must be reviewed before final removal.
"""

from pathlib import Path
from itertools import combinations
from difflib import SequenceMatcher
import re
import unicodedata

import pandas as pd
import numpy as np


# ---------------------------------------------------------
# 1. PROJECT PATHS AND CONFIGURATION
# ---------------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = ROOT_DIR / "data" / "raw"
OUTPUT_DIR = ROOT_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

INPUT_FILES = {
    "Scopus": RAW_DIR / "scopus_results.csv",
    "Web of Science": RAW_DIR / "wos_results.csv",
}

# Similarity threshold for potential fuzzy duplicates.
FUZZY_THRESHOLD = 0.94


# ---------------------------------------------------------
# 2. COLUMN NAME NORMALISATION
# ---------------------------------------------------------

def clean_column_name(name):
    """Convert column names to a comparable format."""
    name = str(name).lower().strip()
    return re.sub(r"[^a-z0-9]", "", name)


COLUMN_ALIASES = {
    "title": [
        "title",
        "articletitle",
        "documenttitle",
        "titre",
    ],
    "authors": [
        "authors",
        "author",
        "authornames",
        "creator",
        "auteurs",
    ],
    "year": [
        "year",
        "publicationyear",
        "coverdate",
        "date",
        "annee",
    ],
    "doi": [
        "doi",
        "digitalobjectidentifier",
    ],
    "abstract": [
        "abstract",
        "description",
        "resume",
    ],
    "keywords": [
        "authorkeywords",
        "keywords",
        "indexkeywords",
        "authorkeyword",
    ],
    "document_type": [
        "documenttype",
        "doctype",
        "publicationtype",
        "type",
    ],
    "source_title": [
        "sourcetitle",
        "journal",
        "publicationname",
        "conferencetitle",
        "proceedingstitle",
    ],
}


def standardise_columns(df):
    """
    Rename available database columns to a common schema.
    Unknown columns are preserved.
    """
    df = df.copy()

    existing_columns = {
        clean_column_name(col): col
        for col in df.columns
    }

    rename_mapping = {}

    for standard_name, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            alias_clean = clean_column_name(alias)

            if alias_clean in existing_columns:
                original_name = existing_columns[alias_clean]
                rename_mapping[original_name] = standard_name
                break

    df = df.rename(columns=rename_mapping)

    return df


# ---------------------------------------------------------
# 3. READ CSV WITH ENCODING FALLBACK
# ---------------------------------------------------------

def read_csv_safely(file_path):
    """Try common encodings to avoid character-reading errors."""

    encodings = ["utf-8-sig", "utf-8", "cp1252", "latin1"]

    for encoding in encodings:
        try:
            return pd.read_csv(
                file_path,
                encoding=encoding,
                dtype=str,
                keep_default_na=False,
            )
        except UnicodeDecodeError:
            continue

    raise ValueError(
        f"Could not read {file_path} using supported encodings."
    )


# ---------------------------------------------------------
# 4. LOAD AND MERGE DATABASE RECORDS
# ---------------------------------------------------------

all_records = []
source_counts = {}

for source_name, file_path in INPUT_FILES.items():

    if not file_path.exists():
        raise FileNotFoundError(
            f"Missing input file: {file_path}"
        )

    df = read_csv_safely(file_path)
    df = standardise_columns(df)

    # Add missing standard fields.
    required_fields = [
        "title",
        "authors",
        "year",
        "doi",
        "abstract",
        "keywords",
        "document_type",
        "source_title",
    ]

    for field in required_fields:
        if field not in df.columns:
            df[field] = ""

    # Preserve original database information.
    df["source"] = source_name

    # Create a unique identifier for each imported record.
    prefix = "SCOPUS" if source_name == "Scopus" else "WOS"

    df["record_id"] = [
        f"{prefix}-{i:05d}"
        for i in range(1, len(df) + 1)
    ]

    source_counts[source_name] = len(df)

    all_records.append(df)

    print(
        f"{source_name}: {len(df)} records imported."
    )


combined = pd.concat(
    all_records,
    ignore_index=True,
    sort=False,
)

print("\nTotal records imported:", len(combined))


# ---------------------------------------------------------
# 5. NORMALISE TITLES AND DOIs
# ---------------------------------------------------------

def normalize_title(title):
    """
    Normalise titles for comparison.
    Original titles remain unchanged.
    """

    if pd.isna(title) or str(title).strip() == "":
        return ""

    title = str(title).lower().strip()

    # Standardise Unicode characters.
    title = unicodedata.normalize("NFKD", title)

    # Remove accents for comparison.
    title = "".join(
        char for char in title
        if not unicodedata.combining(char)
    )

    # Replace punctuation with spaces.
    title = re.sub(r"[^\w\s]", " ", title)

    # Remove repeated spaces.
    title = re.sub(r"\s+", " ", title)

    return title.strip()


def normalize_doi(doi):
    """Standardise DOI values."""

    if pd.isna(doi) or str(doi).strip() == "":
        return ""

    doi = str(doi).lower().strip()

    doi = re.sub(
        r"^https?://(dx\.)?doi\.org/",
        "",
        doi,
    )

    doi = re.sub(r"^doi:\s*", "", doi)

    return doi.strip().rstrip(" .;,)")


def normalize_authors(authors):
    """Create a simplified author comparison field."""

    if pd.isna(authors):
        return ""

    authors = str(authors).lower().strip()
    authors = re.sub(r"[^\w\s]", " ", authors)
    authors = re.sub(r"\s+", " ", authors)

    return authors.strip()


combined["title_normalized"] = (
    combined["title"].apply(normalize_title)
)

combined["doi_normalized"] = (
    combined["doi"].apply(normalize_doi)
)

combined["authors_normalized"] = (
    combined["authors"].apply(normalize_authors)
)

combined["year_normalized"] = (
    combined["year"]
    .astype(str)
    .str.extract(r"(\d{4})", expand=False)
    .fillna("")
)

# Save the merged and normalised dataset.
combined.to_csv(
    OUTPUT_DIR / "combined_records.csv",
    index=False,
    encoding="utf-8-sig",
)

print("Combined dataset saved.")


# ---------------------------------------------------------
# 6. DUPLICATE CANDIDATE DETECTION
# ---------------------------------------------------------

candidate_pairs = []
seen_pairs = set()


def add_candidate(index_a, index_b, match_type, similarity=None):
    """Add a pair once, preserving the original record IDs."""

    record_a = combined.loc[index_a]
    record_b = combined.loc[index_b]

    id_a = record_a["record_id"]
    id_b = record_b["record_id"]

    pair_key = tuple(sorted([id_a, id_b]))

    if pair_key in seen_pairs:
        return

    seen_pairs.add(pair_key)

    candidate_pairs.append({
        "record_id_1": id_a,
        "record_id_2": id_b,
        "title_1": record_a["title"],
        "title_2": record_b["title"],
        "doi_1": record_a["doi"],
        "doi_2": record_b["doi"],
        "authors_1": record_a["authors"],
        "authors_2": record_b["authors"],
        "year_1": record_a["year"],
        "year_2": record_b["year"],
        "source_1": record_a["source"],
        "source_2": record_b["source"],
        "match_type": match_type,
        "similarity": similarity,
        "decision": "",
        "keep_record_id": "",
        "remove_record_id": "",
    })


# ---------------------------------------------------------
# 6A. PRIORITY 1: EXACT DOI MATCH
# ---------------------------------------------------------

records_with_doi = combined[
    combined["doi_normalized"] != ""
]

for doi, group in records_with_doi.groupby("doi_normalized"):

    if len(group) > 1:

        for index_a, index_b in combinations(group.index, 2):
            add_candidate(
                index_a,
                index_b,
                match_type="Exact DOI",
                similarity=1.0,
            )


# ---------------------------------------------------------
# 6B. PRIORITY 2: EXACT NORMALISED TITLE
# ---------------------------------------------------------

records_with_title = combined[
    combined["title_normalized"] != ""
]

for title, group in records_with_title.groupby("title_normalized"):

    if len(group) > 1:

        for index_a, index_b in combinations(group.index, 2):
            add_candidate(
                index_a,
                index_b,
                match_type="Exact normalised title",
                similarity=1.0,
            )


# ---------------------------------------------------------
# 6C. PRIORITY 3: FUZZY TITLE MATCH
# ---------------------------------------------------------

# Compare records from the same publication year.
# Similar titles are candidates only, not confirmed duplicates.

records_with_year = combined[
    (combined["title_normalized"] != "")
    & (combined["year_normalized"] != "")
]

for year, group in records_with_year.groupby("year_normalized"):

    if len(group) < 2:
        continue

    for index_a, index_b in combinations(group.index, 2):

        record_a = combined.loc[index_a]
        record_b = combined.loc[index_b]

        title_a = record_a["title_normalized"]
        title_b = record_b["title_normalized"]

        if title_a == title_b:
            continue

        similarity = SequenceMatcher(
            None,
            title_a,
            title_b,
        ).ratio()

        authors_a = record_a["authors_normalized"]
        authors_b = record_b["authors_normalized"]

        author_similarity = 0.0

        if authors_a and authors_b:
            author_similarity = SequenceMatcher(
                None,
                authors_a,
                authors_b,
            ).ratio()

        if (
            similarity >= FUZZY_THRESHOLD
            and (
                author_similarity >= 0.50
                or similarity >= 0.98
            )
        ):
            add_candidate(
                index_a,
                index_b,
                match_type="Fuzzy title and author candidate",
                similarity=round(similarity, 3),
            )


# ---------------------------------------------------------
# 7. EXPORT DUPLICATE CANDIDATES
# ---------------------------------------------------------

candidate_columns = [
    "record_id_1",
    "record_id_2",
    "title_1",
    "title_2",
    "doi_1",
    "doi_2",
    "authors_1",
    "authors_2",
    "year_1",
    "year_2",
    "source_1",
    "source_2",
    "match_type",
    "similarity",
    "decision",
    "keep_record_id",
    "remove_record_id",
]

candidates = pd.DataFrame(
    candidate_pairs,
    columns=candidate_columns,
)

candidates.to_csv(
    OUTPUT_DIR / "duplicate_candidates.csv",
    index=False,
    encoding="utf-8-sig",
)

# Create a separate template for manual decisions.
decision_template = candidates[
    [
        "record_id_1",
        "record_id_2",
        "match_type",
        "similarity",
        "decision",
        "keep_record_id",
        "remove_record_id",
    ]
].copy()

decision_template.to_csv(
    OUTPUT_DIR / "duplicate_decisions_template.csv",
    index=False,
    encoding="utf-8-sig",
)


# ---------------------------------------------------------
# 8. SUMMARY
# ---------------------------------------------------------

print("\n========== LAB 5 SUMMARY ==========")

for source_name, count in source_counts.items():
    print(f"{source_name}: {count}")

print("Total imported records:", len(combined))

print("Potential duplicate pairs:", len(candidates))

if not candidates.empty:
    print("\nCandidates by detection method:")
    print(candidates["match_type"].value_counts())

print("\nFiles generated:")
print("- combined_records.csv")
print("- duplicate_candidates.csv")
print("- duplicate_decisions_template.csv")

print("\nNext step:")
print(
    "Review duplicate_candidates.csv and complete "
    "duplicate_decisions_template.csv before running script 2."
)
