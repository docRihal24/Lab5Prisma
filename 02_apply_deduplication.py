
"""
LAB 5 - Apply Verified Deduplication Decisions

Input:
    data/processed/combined_records.csv
    data/processed/duplicate_decisions_template.csv

Outputs:
    data/processed/final_dataset_for_screening.csv
    data/processed/confirmed_duplicates_log.csv
    data/processed/prisma_report.csv
    data/processed/source_summary.csv

Only records explicitly marked as confirmed duplicates are removed.
"""

from pathlib import Path

import pandas as pd


# ---------------------------------------------------------
# 1. PROJECT PATHS
# ---------------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = ROOT_DIR / "data" / "processed"

COMBINED_FILE = PROCESSED_DIR / "combined_records.csv"

DECISIONS_FILE = (
    PROCESSED_DIR / "duplicate_decisions_template.csv"
)


# ---------------------------------------------------------
# 2. LOAD INPUT FILES
# ---------------------------------------------------------

if not COMBINED_FILE.exists():
    raise FileNotFoundError(
        "combined_records.csv not found. "
        "Run script 1 first."
    )

if not DECISIONS_FILE.exists():
    raise FileNotFoundError(
        "duplicate_decisions_template.csv not found. "
        "Run script 1 first."
    )

records = pd.read_csv(
    COMBINED_FILE,
    dtype=str,
    keep_default_na=False,
)

decisions = pd.read_csv(
    DECISIONS_FILE,
    dtype=str,
    keep_default_na=False,
)

records_before = len(records)

print("Records before deduplication:", records_before)


# ---------------------------------------------------------
# 3. CHECK REQUIRED COLUMNS
# ---------------------------------------------------------

required_record_columns = [
    "record_id",
    "title",
    "source",
]

required_decision_columns = [
    "record_id_1",
    "record_id_2",
    "decision",
    "keep_record_id",
    "remove_record_id",
]

for column in required_record_columns:
    if column not in records.columns:
        raise ValueError(
            f"Missing column in combined dataset: {column}"
        )

for column in required_decision_columns:
    if column not in decisions.columns:
        raise ValueError(
            f"Missing column in decision file: {column}"
        )


# ---------------------------------------------------------
# 4. VALIDATE RECORD IDENTIFIERS
# ---------------------------------------------------------

if records["record_id"].duplicated().any():
    raise ValueError(
        "Record IDs are not unique. "
        "Check the combined dataset."
    )

valid_ids = set(records["record_id"])


# ---------------------------------------------------------
# 5. APPLY MANUAL DECISIONS
# ---------------------------------------------------------

remove_ids = set()
keep_ids = set()
duplicate_log_rows = []

for _, row in decisions.iterrows():

    decision = str(row["decision"]).strip().lower()

    if decision == "":
        continue

    if decision in ["not_duplicate", "not duplicate"]:
        continue

    if decision != "duplicate":
        raise ValueError(
            f"Invalid decision: {decision}. "
            "Use 'duplicate' or 'not_duplicate'."
        )

    keep_id = str(row["keep_record_id"]).strip()
    remove_id = str(row["remove_record_id"]).strip()

    if not keep_id or not remove_id:
        raise ValueError(
            "Confirmed duplicates must have both "
            "keep_record_id and remove_record_id."
        )

    if keep_id == remove_id:
        raise ValueError(
            "The keep and remove IDs cannot be identical."
        )

    if keep_id not in valid_ids:
        raise ValueError(
            f"Unknown keep_record_id: {keep_id}"
        )

    if remove_id not in valid_ids:
        raise ValueError(
            f"Unknown remove_record_id: {remove_id}"
        )

    if remove_id in keep_ids:
        raise ValueError(
            f"{remove_id} is marked to be retained in "
            "another decision but also marked for removal."
        )

    remove_ids.add(remove_id)
    keep_ids.add(keep_id)

    duplicate_log_rows.append({
        "keep_record_id": keep_id,
        "remove_record_id": remove_id,
        "decision": "duplicate",
        "match_type": row.get("match_type", ""),
        "similarity": row.get("similarity", ""),
    })


# Check that no record is simultaneously retained and removed.
conflicts = remove_ids.intersection(keep_ids)

if conflicts:
    raise ValueError(
        "Conflicting decisions detected for record IDs: "
        + ", ".join(sorted(conflicts))
        + ". Review the decision file."
    )


# ---------------------------------------------------------
# 6. CREATE CONFIRMED DUPLICATE LOG
# ---------------------------------------------------------

duplicates_log = pd.DataFrame(
    duplicate_log_rows
)

if not duplicates_log.empty:

    duplicates_log = duplicates_log.merge(
        records,
        left_on="remove_record_id",
        right_on="record_id",
        how="left",
    )

else:
    duplicates_log = pd.DataFrame(
        columns=[
            "keep_record_id",
            "remove_record_id",
            "decision",
            "match_type",
            "similarity",
            "record_id",
            "title",
            "source",
        ]
    )

duplicates_log.to_csv(
    PROCESSED_DIR / "confirmed_duplicates_log.csv",
    index=False,
    encoding="utf-8-sig",
)


# ---------------------------------------------------------
# 7. CREATE FINAL DATASET
# ---------------------------------------------------------

clean_records = records[
    ~records["record_id"].isin(remove_ids)
].copy()

records_after = len(clean_records)

duplicates_removed = len(remove_ids)

# Remove internal comparison columns from the screening export.
internal_columns = [
    "title_normalized",
    "doi_normalized",
    "authors_normalized",
    "year_normalized",
]

clean_records = clean_records.drop(
    columns=internal_columns,
    errors="ignore",
)

clean_records.to_csv(
    PROCESSED_DIR / "final_dataset_for_screening.csv",
    index=False,
    encoding="utf-8-sig",
)


# ---------------------------------------------------------
# 8. CREATE PRISMA SUMMARY
# ---------------------------------------------------------

prisma_data = {
    "metric": [
        "Records identified before deduplication",
        "Duplicate records confirmed and removed",
        "Records remaining after deduplication",
        "Records ready for screening",
    ],
    "count": [
        records_before,
        duplicates_removed,
        records_after,
        records_after,
    ],
}

prisma_report = pd.DataFrame(prisma_data)

prisma_report.to_csv(
    PROCESSED_DIR / "prisma_report.csv",
    index=False,
    encoding="utf-8-sig",
)


# ---------------------------------------------------------
# 9. CREATE SOURCE SUMMARY
# ---------------------------------------------------------

source_before = (
    records.groupby("source")
    .size()
    .rename("records_before")
)

removed_records = records[
    records["record_id"].isin(remove_ids)
]

source_removed = (
    removed_records.groupby("source")
    .size()
    .rename("duplicates_removed")
)

source_summary = pd.concat(
    [source_before, source_removed],
    axis=1,
).fillna(0)

source_summary["duplicates_removed"] = (
    source_summary["duplicates_removed"].astype(int)
)

source_summary["records_after"] = (
    source_summary["records_before"]
    - source_summary["duplicates_removed"]
)

source_summary = source_summary.reset_index()

source_summary.to_csv(
    PROCESSED_DIR / "source_summary.csv",
    index=False,
    encoding="utf-8-sig",
)


# ---------------------------------------------------------
# 10. FINAL VALIDATION
# ---------------------------------------------------------

assert records_before == (
    records_after + duplicates_removed
), "Record count reconciliation failed."

assert not clean_records["record_id"].duplicated().any(), (
    "Duplicate record IDs remain."
)

assert clean_records["title"].str.strip().ne("").all(), (
    "Some records have missing titles. Review the dataset."
)

assert clean_records["source"].str.strip().ne("").all(), (
    "Some records have missing source information."
)

# Check remaining DOI duplicates.
if "doi_normalized" in records.columns:

    remaining_doi_records = records[
        (~records["record_id"].isin(remove_ids))
        & (records["doi_normalized"].str.strip() != "")
    ]

    remaining_doi_duplicates = (
        remaining_doi_records[
            remaining_doi_records.duplicated(
                subset=["doi_normalized"],
                keep=False,
            )
        ]
    )

    print(
        "Remaining records involved in repeated DOI groups:",
        len(remaining_doi_duplicates),
    )


# ---------------------------------------------------------
# 11. DISPLAY FINAL RESULTS
# ---------------------------------------------------------

print("\n========== LAB 5 FINAL RESULTS ==========")

print("Records before deduplication:", records_before)
print("Confirmed duplicates removed:", duplicates_removed)
print("Records after deduplication:", records_after)

print("\nSource summary:")
print(source_summary.to_string(index=False))

print("\nGenerated files:")
print("- final_dataset_for_screening.csv")
print("- confirmed_duplicates_log.csv")
print("- prisma_report.csv")
print("- source_summary.csv")

print("\nValidation completed successfully.")
