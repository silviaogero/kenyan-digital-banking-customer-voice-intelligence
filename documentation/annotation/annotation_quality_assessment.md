
# Annotation Quality Assessment

**Project:** Kenyan Digital Banking Customer Voice Intelligence  
**Assessment:** Inter-Annotator Agreement  
**Dataset:** Google Play Store reviews from Equity Mobile, KCB Mobile and MCo-opCash Retail

---

## 1. Purpose of the Assessment

The purpose of this assessment is to evaluate the consistency and reliability of the manual annotation process used to classify customer reviews from the three selected Kenyan digital banking applications.

Since the project uses supervised machine learning, the quality of the annotated dataset is important. Inconsistent labels may introduce noise into the training data and affect the performance of the classification models.

To assess annotation consistency, two annotators independently classified the same sample of reviews using the agreed annotation guidelines and category definitions.

The assessment focuses primarily on agreement in primary categories, while secondary category agreement is examined separately because secondary labels are optional.

## 2. Assessment Methodology

### 2.1 Sample Selection

A subset of 120 reviews was selected from the existing manually annotated dataset of 1,200 reviews.

The sample was distributed equally across the three banking applications:

| Banking application | Reviews selected |
|---|---:|
| Equity Mobile | 40 |
| KCB Mobile | 40 |
| MCo-opCash Retail | 40 |
| **Total** | **120** |

Reviews were selected using stratified random sampling based on customer ratings to maintain representation across the rating groups within each application.

### 2.2 Independent Annotation

Two annotators independently classified the same 120 reviews.

Both annotators were provided with separate annotation workbooks containing the review ID, application name, review date, rating and review text.

The following procedures were followed:

1. Both annotators used the same annotation guidelines and category definitions.
2. Each annotator independently assigned one primary category to every review.
3. Secondary categories were assigned only when an additional distinct issue was identified.
4. Annotators did not consult each other or view each other's classifications before completing their independent annotation.
5. The completed workbooks were compared using the review ID as the matching identifier.

### 2.3 Assessment Measures

The assessment uses the following measures:

- **Percentage Agreement:** Measures the proportion of reviews assigned the same category by both annotators.
- **Cohen's Kappa:** Measures agreement between two annotators while accounting for the agreement that could occur by chance.
- **Confusion Matrix:** Shows how the categories assigned by the two annotators compare and identifies categories with frequent disagreements.
- **Disagreement Analysis:** Examines cases where annotators assigned different categories and identifies recurring sources of inconsistency.

Primary and secondary categories are assessed separately.

## 3. Primary Category Agreement

Primary category agreement is the main measure of annotation reliability because every review must have exactly one primary category.

The assessment compares the primary categories assigned independently by Annotator A and Annotator B.

### 3.1 Primary Category Results

| Assessment measure | Result |
|---|---|
| Total reviews assessed | 120 |
| Reviews with matching primary categories | [106] |
| Primary category disagreements | [14] |
| Percentage agreement | [88.33]% |
| Cohen's Kappa | [0.804] |


**Interpretation:**

The primary category assessment achieved a percentage agreement of **88.33%**, meaning that the two annotators assigned the same primary category to 106 out of the 120 reviews assessed.

Cohen's Kappa was **0.804**, indicating strong agreement beyond what would be expected by chance. This suggests that the annotators applied the agreed category definitions and annotation guidelines consistently across most of the reviewed cases.

Although some disagreements were identified, the results indicate that the annotation process has a good level of consistency and provides a reasonable foundation for preparing the labelled dataset for supervised machine learning.

The 14 disagreements will be examined further using the primary category disagreement log to identify recurring classification challenges and agree on final labels.


### 3.2 Primary Category Confusion Matrix

The following confusion matrix compares the primary categories assigned by Annotator A (rows) against those assigned by Annotator B (columns).

| Annotator A \ Annotator B | APP_PERFORMANCE | CUSTOMER_SUPPORT | FEES_CHARGES | LOGIN_AUTHENTICATION | OTHER / UNCLEAR | POSITIVE_EXPERIENCE | SERVICE_LIMITATIONS | TRANSACTION_ISSUES |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| APP_PERFORMANCE | 6 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |
| CUSTOMER_SUPPORT | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| FEES_CHARGES | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| LOGIN_AUTHENTICATION | 0 | 0 | 0 | 14 | 0 | 0 | 0 | 0 |
| OTHER / UNCLEAR | 5 | 0 | 0 | 0 | 7 | 0 | 1 | 0 |
| POSITIVE_EXPERIENCE | 0 | 0 | 0 | 0 | 0 | 72 | 0 | 0 |
| SERVICE_LIMITATIONS | 1 | 0 | 0 | 1 | 0 | 1 | 3 | 1 |
| TRANSACTION_ISSUES | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 2 |

**Interpretation:**

The diagonal values represent reviews where both annotators assigned the same primary category, while values outside the diagonal represent disagreements.

The matrix shows 106 matching classifications and 14 disagreements across the 120 reviews assessed.

POSITIVE_EXPERIENCE had the highest number of matching classifications, with 72 agreements. Disagreements were particularly noticeable between OTHER / UNCLEAR and APP_PERFORMANCE, suggesting that some vague or broadly negative reviews may require closer examination when distinguishing them from specific application performance issues.

The disagreement cases will be examined against the original review text and the agreed annotation guidelines.

## 4. Secondary Category Agreement

Secondary categories are optional and are assigned only when a review communicates an additional distinct issue alongside the primary issue.

For this reason, secondary category agreement is examined separately from primary category agreement.

Missing secondary category values are treated as the absence of an additional category, rather than automatically being considered annotation errors.

### 4.1 Secondary Category Results

| Assessment measure | Result |
|---|---|
| Total reviews assessed | 120 |
| Matching secondary annotations | [110] |
| Secondary category disagreements | 10 |
| Secondary category agreement | [91.67]% |

**Interpretation:**

The secondary category assessment achieved an agreement rate of **91.67%**, with both annotators assigning matching secondary category labels to 110 out of the 120 reviews assessed.

Of the 10 disagreements identified, **9 cases (90%)** occurred where one annotator assigned a secondary category while the other left the field blank. The remaining **1 case (10%)** involved both annotators assigning a secondary category but selecting different categories.

This indicates that most disagreements arose from differences in deciding whether a review communicated an additional distinct issue, rather than differences in identifying the specific secondary category.

Since secondary categories are optional, these differences do not automatically indicate incorrect annotation. However, they highlight the importance of consistently applying the guidelines when deciding whether an additional issue warrants a secondary label.

The identified disagreements will be reviewed and resolved using the agreed annotation guidelines.

### 4.2 Secondary Category Disagreement Analysis

The secondary category disagreements were extracted into a separate disagreement log for manual review.

The review process considers:

- Whether the review genuinely communicates a second distinct issue.
- Whether one annotator assigned a secondary category unnecessarily.
- Whether both annotators identified an additional issue but selected different categories.
- Whether the original category definitions provide sufficient guidance for assigning secondary labels.

A blank secondary category is retained when the review communicates only one identifiable issue.

## 5. Disagreement Identification and Resolution

Disagreements were identified by comparing the independent annotations using the review ID.

The identified disagreements were reviewed and resolved through a group discussion involving four project team members. The team examined the original review text, compared the annotators' assigned categories and applied the agreed annotation guidelines to determine the final classifications.

Separate disagreement logs were created for primary and secondary category disagreements.

The logs contain the information required to review each case, including:

- Review ID.
- Banking application.
- Original review text.
- Annotator A's category.
- Annotator B's category.
- Reason for disagreement.
- Agreed final category.
- Resolution notes.

### 5.1 Primary Category Disagreements

A total of 14 primary category disagreements were identified.

Each disagreement is reviewed against the agreed annotation guidelines.

The annotators discuss the evidence in the original review and determine the most appropriate final primary category.

### 5.2 Secondary Category Disagreements

A total of 10 secondary category disagreements were identified.

These cases are reviewed separately because secondary categories are optional.

The review determines whether an additional category is justified or whether the secondary category should remain blank.

### 5.3 Disagreement Resolution Principles

The following principles guide the resolution process:

1. The original review text is the primary source of evidence.
2. The agreed category definitions and decision rules must be followed.
3. Annotators must not infer issues that are not communicated by the customer.
4. Secondary categories should only be retained when a distinct additional issue is present.
5. Final decisions and explanations must be recorded in the disagreement logs.
6. Recurring disagreements should be used to identify areas where the annotation guidelines may require clarification.
7. Final disagreement resolutions were agreed upon through group discussion involving four project team members.

## 6. Common Sources of Disagreement

The following areas are examined during disagreement resolution:

| Potential source | Description |
|---|---|
| Overlapping categories | Reviews that appear to fit more than one category, particularly APP_PERFORMANCE, TRANSACTION_ISSUES and SERVICE_LIMITATIONS. |
| Multiple issues | Reviews communicating more than one problem, making primary and secondary category selection difficult. |
| Ambiguous wording | Reviews that do not clearly explain the customer's experience. |
| Kenyan language variations | Sheng, Kiswahili, code-switching, abbreviations and locally understood expressions. |
| Optional secondary labels | Differences in deciding whether a review contains an additional distinct issue. |

Only sources confirmed during the manual disagreement review should be reported as actual causes of disagreement.

## 7. Annotation Quality Improvements

Findings from the assessment should be used to improve consistency across the remaining annotated reviews.

Potential improvements include:

- Clarifying category boundaries where repeated disagreements occur.
- Providing additional examples for overlapping categories.
- Reinforcing the distinction between technical application problems and failed transactions.
- Improving guidance on when secondary categories should be assigned.
- Documenting recurring Sheng and code-switching expressions that require contextual interpretation.
- Applying agreed clarifications consistently when reviewing the wider annotated dataset.

Any changes to the annotation guidelines should be documented and communicated to all annotators.

## 8. Assessment Conclusion

The inter-annotator agreement assessment provides an opportunity to evaluate the consistency of the manually labelled dataset before using it to train supervised machine learning models.

Primary category agreement is used as the main indicator of annotation consistency, while secondary category agreement is evaluated separately because secondary labels are optional.

All identified disagreements were reviewed and resolved through a group discussion involving four project team members. Final decisions were documented in the corresponding disagreement logs.

The assessment findings informed the annotation process and provided an opportunity to clarify category boundaries and improve consistency across the labelled dataset before supervised machine learning model development.

---

## 9. Supporting Project Artefacts

The following files support the annotation quality assessment:

| Artefact | Description |
|---|---|
| `annotation_guidelines_and_category_definitions.md` | Defines the annotation categories, instructions and decision rules. |
| `quality_assessment_person_A.xlsx` | Independent annotation workbook for Annotator A. |
| `quality_assessment_person_B.xlsx` | Independent annotation workbook for Annotator B. |
| `disagreement_log.xlsx` | Records primary category disagreements and their resolutions. |
| `secondary_category_disagreement_log.xlsx` | Records secondary category disagreements and their resolutions. |
| `annotation_quality_assessment.ipynb` | Contains the Python workflow used to compare annotations and calculate agreement measures. |

