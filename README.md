# Lab5Prisma

# LAB 5: Bibliographic Data Consolidation and Deduplication

## 1. Research Context

**Research title:**

*Digital Twins and Extended Reality for Smart Teacher Training: Generative AI Agents, Multimodal Feedback and Adaptive Recommendation Systems.*

### Objective

The objective of Lab 5 is to consolidate the bibliographic references collected during Lab 4, identify duplicate publications and prepare a clean dataset for the screening stage.

This laboratory follows the research protocol established in the previous labs.

The review focuses on five research dimensions:

1. Digital twin architectures and XR technologies for smart classrooms.
2. Immersive environments for initial and continuing teacher training.
3. Generative AI agents and multi-agent systems for simulating teaching interactions.
4. Multimodal analysis and automatic feedback for teacher performance assessment.
5. Adaptive recommendation systems for personalised teacher training.

### Databases and tools used

The bibliographic collection is based exclusively on:

- Scopus
- Web of Science (WoS)

**Reference management and deduplication tool:** Rayyan.

Python may also be used for optional metadata inspection and validation. However, Rayyan remains the principal tool used for the deduplication workflow.

---

## 2. Importing the Bibliographic Records

The first step is to gather the original exports produced during Lab 4.

The exported records from Scopus and Web of Science must be imported into the same Rayyan review project.

### Initial record inventory

| Database | Export format | Number of records |
|---|---|---:|
| Scopus | CSV / RIS | |
| Web of Science | CSV / RIS | |
| **Total** | | |

The total number of records is calculated as:

`Total records = Scopus records + Web of Science records`

The original exports must be preserved without modification.

### Import procedure in Rayyan

1. Open the Rayyan project created for the systematic literature review.
2. Import the Scopus bibliographic export.
3. Import the Web of Science bibliographic export.
4. Verify that both collections have been imported successfully.
5. Check a sample of records to confirm that titles, authors, publication years and abstracts are displayed correctly.
6. Open the duplicate-detection functionality.

It is important to preserve the original database source whenever possible. This information will help document the contribution of each database in the final review.

---

## 3. Initial Metadata Inspection

Before deduplication, bibliographic metadata must be checked for consistency.

The two databases may use different metadata structures and field names.

For example:

| Metadata | Scopus | Web of Science |
|---|---|---|
| Title | Title | Article Title |
| Authors | Authors | Author Names |
| Year | Year | Publication Year |
| DOI | DOI | DOI |
| Abstract | Abstract | Abstract |
| Source | Scopus | Web of Science |

### Essential metadata fields

The following fields are particularly important:

- Publication title.
- Authors.
- Publication year.
- DOI.
- Abstract.
- Document type.
- Journal or conference title.
- Original database.

### Quality considerations

Some records may contain incomplete information, such as missing abstracts or DOIs.

These records should not automatically be excluded. Missing metadata should be documented and corrected when reliable information is available.

---

## 4. Metadata Normalisation

Metadata normalisation facilitates the comparison of bibliographic records.

Two references may represent the same publication even if their metadata differs slightly.

For example:

- `Digital Twins for Teacher Training`
- `DIGITAL TWINS FOR TEACHER TRAINING`

These titles differ in capitalisation but may refer to the same publication.

Similarly, a DOI may appear in different formats:

- `10.1234/example.2025`
- `https://doi.org/10.1234/example.2025`
- `https://dx.doi.org/10.1234/example.2025`

### Normalisation rules

The following operations can be applied:

1. Convert titles to lowercase for comparison.
2. Remove unnecessary spaces.
3. Standardise punctuation.
4. Standardise DOI formatting.
5. Preserve the original metadata for verification.

Normalisation should create comparison fields without modifying the original bibliographic information.

### Optional Python example

The following script illustrates how titles and DOIs can be normalised if the exported records are also inspected using Python.

```python
import pandas as pd
import re
import unicodedata

def normalize_title(title):
    if pd.isna(title):
        return ""

    title = str(title).lower().strip()

    # Standardise Unicode characters
    title = unicodedata.normalize("NFKC", title)

    # Replace punctuation with spaces
    title = re.sub(r"[^\w\s]", " ", title)

    # Remove repeated spaces
    title = re.sub(r"\s+", " ", title)

    return title.strip()


def normalize_doi(doi):
    if pd.isna(doi):
        return ""

    doi = str(doi).lower().strip()

    doi = doi.replace("https://doi.org/", "")
    doi = doi.replace("http://doi.org/", "")
    doi = doi.replace("https://dx.doi.org/", "")
    doi = doi.replace("http://dx.doi.org/", "")

    return doi.strip()


# Example:
# df["title_normalized"] = df["title"].apply(normalize_title)
# df["doi_normalized"] = df["doi"].apply(normalize_doi)
```

**Important:** Normalised titles are comparison tools, not proof that two publications are identical.

---

## 5. Deduplication Strategy

Deduplication follows a hierarchy of criteria, starting with the most reliable identifiers.

### Priority 1: Exact DOI Match

The DOI is generally the strongest identifier for detecting duplicate bibliographic records.

If two records have the same valid DOI, they are strong duplicate candidates.

However, the records should still be checked for metadata errors.

### Priority 2: Identical Normalised Titles

When the DOI is missing, identical normalised titles can indicate a duplicate.

The authors, publication year and publication source should also be compared.

### Priority 3: Similar Titles and Authors

Some records may have slightly different titles because of:

- Differences in punctuation.
- Variations in spelling.
- Abbreviated titles.
- Small differences in metadata.

In these cases, title similarity should be combined with author information and publication details.

### Priority 4: Manual Verification

Potential duplicates must be checked manually when the available metadata is insufficient.

The verification should consider:

- Title.
- Authors.
- DOI.
- Publication year.
- Journal or conference.
- Volume and page information.
- Abstract.
- Document type.

### Deduplication decision table

| Criterion | Reliability | Action |
|---|---|---|
| Same valid DOI | Very high | Verify and confirm |
| Same normalised title and authors | High | Compare metadata |
| Similar title and same authors | Medium | Manual verification |
| Same title and year only | Limited | Manual verification |
| Same research topic but different publications | Not a duplicate | Retain both |

---

## 6. Deduplication Using Rayyan

Rayyan was used as the principal tool for identifying and reviewing duplicate references.

### Procedure

1. Open the imported reference collection.
2. Use Rayyan's duplicate-detection functionality.
3. Examine the suggested duplicate pairs.
4. Compare the bibliographic information of each pair.
5. Confirm whether the records represent the same publication.
6. Resolve confirmed duplicates.
7. Keep potentially distinct publications.
8. Record the number of confirmed duplicates removed.

### Manual verification

Automatic duplicate detection is not sufficient for every case.

For example, two publications may have:

- Similar titles.
- The same authors.
- The same publication year.

However, one may be a conference paper and the other an extended journal article.

These publications should not automatically be treated as duplicates.

A conference paper and a journal extension are separate bibliographic publications, even when they report the same underlying research.

They should be retained when both satisfy the review's eligibility criteria.

### Deduplication log

| Record pair | DOI comparison | Title comparison | Final decision | Reason |
|---|---|---|---|---|
| | | | | |
| | | | | |
| | | | | |

Possible decisions:

- Confirmed duplicate.
- Not a duplicate.
- Requires further verification.

---

## 7. Distinguishing Duplicate Publications from Related Studies

An important methodological issue is distinguishing between:

**A true duplicate:** The same publication appears in more than one database.

**Related but distinct publications:** Two different publications report the same study, research project or experimental work.

For example, a conference paper may later be extended into a journal article.

Even if the two publications share authors, methodology and research objectives, they have different bibliographic identities.

### How to distinguish them

The following information should be compared:

1. DOI.
2. Publication type.
3. Publication venue.
4. Volume and page numbers.
5. Publication year.
6. Abstract and full-text content, when necessary.

The objective is to eliminate repeated records without accidentally excluding relevant scientific publications.

---

## 8. Recording Deduplication Results

The number of records must be documented before and after deduplication.

### Deduplication summary

| Indicator | Number |
|---|---:|
| Records imported from Scopus | |
| Records imported from Web of Science | |
| Total records before deduplication | |
| Duplicate records identified | |
| Duplicate records confirmed and removed | |
| Records remaining after deduplication | |

The number of unique records is calculated as:

`Records remaining = Total records before deduplication - Confirmed duplicate records removed`

The number of duplicate records identified by Rayyan may differ from the number of confirmed duplicates removed.

This is because some suggested pairs may not represent genuine duplicates.

---

## 9. PRISMA 2020 Traceability

The deduplication process contributes to the PRISMA 2020 flow diagram.

The following information must be preserved:

- Number of records identified in Scopus.
- Number of records identified in Web of Science.
- Total number of records imported.
- Number of duplicate records removed.
- Number of records remaining after deduplication.

### PRISMA tracking table

| PRISMA element | Number |
|---|---:|
| Records identified from Scopus | |
| Records identified from Web of Science | |
| Total records identified | |
| Duplicate records removed | |
| Records remaining after deduplication | |
| Records ready for title and abstract screening | |

The number of records ready for screening should correspond to the unique records remaining after deduplication, unless other records were removed for separately documented reasons.

The original exports and Rayyan deduplication decisions should be preserved to ensure reproducibility.

---

## 10. Final Dataset Preparation

After deduplication, the resulting collection becomes the input dataset for Lab 6.

The final records should retain the following bibliographic information:

| Field | Description |
|---|---|
| `id` | Unique record identifier |
| `title` | Publication title |
| `authors` | Authors |
| `year` | Publication year |
| `doi` | DOI, if available |
| `abstract` | Abstract, if available |
| `source` | Original database |
| `document_type` | Journal article or conference paper |
| `keywords` | Available keywords |
| `source_title` | Journal or conference proceedings |

### Final quality checklist

- [ ] Scopus records have been imported.
- [ ] Web of Science records have been imported.
- [ ] Bibliographic metadata has been checked.
- [ ] Potential duplicates have been reviewed.
- [ ] Confirmed duplicates have been resolved.
- [ ] Distinct publications have been retained.
- [ ] Original database information has been preserved.
- [ ] PRISMA counts have been documented.
- [ ] The original export files have been preserved.
- [ ] The final collection is ready for screening.

---

## 11. Questions of Verification

### Question 1: Why is it important to normalise titles before comparing them?

Title normalisation reduces differences caused by formatting variations.

For example:

- `Digital Twins for Teacher Training` and `DIGITAL TWINS FOR TEACHER TRAINING` differ in capitalisation.
- `AI: A New Approach to Education` and `AI A New Approach to Education` differ in punctuation.

Without normalisation, these records might not be recognised as potential duplicates.

### Question 2: What is the difference between a true duplicate and two distinct publications reporting the same study?

A true duplicate is the same publication indexed more than once.

Two distinct publications may report the same research project but have different publication identities, such as a conference paper and an extended journal article.

The DOI, publication type, venue, pagination and content can help distinguish these cases.

### Question 3: Why is PRISMA traceability essential?

PRISMA traceability ensures that the selection process is transparent and reproducible.

It allows readers to understand how many records were collected, how many duplicates were removed and how many publications remained for screening.

Without this documentation, it becomes difficult to verify the reliability of the bibliographic selection process.

---

## 12. Practical Challenges

### Challenge 1: Identify Duplicate Publications

Consider the following fictional references:

| ID | Title | DOI | Author | Year |
|---|---|---|---|---|
| R1 | Deep Learning for Digital Education | 10.123/example1 | Smith, J. | 2023 |
| R2 | Deep Learning for Digital Education | 10.123/example1 | Smith, John | 2023 |
| R3 | Deep Learning for Digital Education Systems | 10.456/example2 | Smith, J. | 2023 |
| R4 | Deep Learning for Digital Education | 10.789/example3 | Doe, A. | 2022 |

**Task:** Identify which records are likely duplicates and justify your decisions.

### Suggested interpretation

- R1 and R2 are strong duplicate candidates because they share the same DOI and title.
- R3 is a different publication candidate because its DOI and title differ.
- R4 should not automatically be considered a duplicate because it has a different DOI, author and publication year, despite sharing the same title.

These are fictional examples intended to illustrate the verification process.

### Challenge 2: Detect Duplicates Without a DOI

Propose a strategy for identifying duplicates when DOI information is unavailable.

A suitable strategy could be:

1. Compare normalised titles.
2. Compare author names.
3. Compare publication years.
4. Compare journal or conference information.
5. Calculate title similarity when necessary.
6. Verify ambiguous cases manually.

---

## 13. What I Learned

Through Lab 5, I learned how to:

- Consolidate bibliographic records from Scopus and Web of Science.
- Inspect and harmonise bibliographic metadata.
- Understand the importance of title and DOI normalisation.
- Apply a hierarchical deduplication strategy.
- Use Rayyan to identify and review duplicate references.
- Distinguish duplicate records from separate publications reporting the same research.
- Document duplicate removal decisions.
- Preserve bibliographic traceability in accordance with PRISMA 2020.
- Prepare a clean reference collection for the screening stage.

---

## 14. Next Steps: Lab 6

The next laboratory will focus on screening publications using their titles and abstracts.

The screening process will apply the inclusion and exclusion criteria established in Lab 2.

The five research questions will guide the relevance assessment:

- **RQ1:** Which architectures, technologies and modelling approaches are used to develop smart classroom digital twins incorporating XR?
- **RQ2:** How are immersive environments and digital twins used to develop teaching and professional skills in initial and continuing teacher training?
- **RQ3:** How are generative AI agents and multi-agent systems integrated into immersive environments to simulate teaching interactions?
- **RQ4:** Which multimodal analysis techniques are used to assess teachers' behaviour and performance and generate automatic feedback?
- **RQ5:** Which adaptive recommendation approaches are proposed to personalise teacher training, and what evidence supports their effectiveness?

The deduplicated collection will serve as the starting point for title and abstract screening in Rayyan.

---

## 15. Final Remarks

Lab 5 represents an essential stage in preparing the bibliographic dataset for the systematic literature review.

By consolidating the Scopus and Web of Science records, reviewing potential duplicates in Rayyan and documenting each decision, the review maintains a transparent and reproducible selection process.

The resulting collection will provide the foundation for Lab 6, where the scientific publications will be screened according to their relevance to digital twins, XR and AI-supported teacher training.

