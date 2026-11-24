# Annotation Quality Assessment

**Project:** Kenyan Digital Banking Customer Voice Intelligence  
**Assessment:** Inter-Annotator Agreement and Annotation Quality Review  
**Dataset:** Google Play Store reviews from Equity Mobile, KCB Mobile and MCo-opCash Retail

---

## 1. Purpose of the Assessment

The purpose of this assessment was to evaluate the consistency and reliability of the manual annotation process used to classify customer reviews from the three selected Kenyan digital banking applications.

Since the project uses supervised machine learning, the quality of the annotated dataset is important. Inconsistent labels may introduce noise into the training data and affect the performance of classification models.

The assessment was conducted in two main stages:

1. **Inter-annotator quality assessment:** Two annotators independently classified a sample of 120 reviews to measure annotation agreement and identify disagreements.
2. **Second manual review:** The remaining 1,080 reviews were reviewed to identify and correct annotation errors and improve consistency across the wider dataset.

The assessment focused primarily on agreement in primary categories, while secondary category agreement was examined separately because secondary labels are optional.

The findings also informed a refinement of the annotation framework, including the consolidation of the FEES_CHARGES category into TRANSACTION_ISSUES.

## 2. Assessment Methodology

### 2.1 Sample Selection

A subset of 120 reviews was selected from the existing manually annotated dataset of 1,200 reviews for the inter-annotator quality assessment.

The sample was distributed equally across the three banking applications:

| Banking application | Reviews selected |
|---|---:|
| Equity Mobile | 40 |
| KCB Mobile | 40 |
| MCo-opCash Retail | 40 |
| **Total** | **120** |

Reviews were selected using stratified random sampling based on customer ratings to maintain representation across rating groups within each application.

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

The assessment used the following measures:

- **Percentage Agreement:** Measures the proportion of reviews assigned the same category by both annotators.
- **Cohen's Kappa:** Measures agreement between two annotators while accounting for agreement that could occur by chance.
- **Confusion Matrix:** Shows how the categories assigned by the two annotators compare and identifies categories with frequent disagreements.
- **Disagreement Analysis:** Examines cases where annotators assigned different categories and identifies recurring sources of inconsistency.

Primary and secondary categories were assessed separately.

## 3. Primary Category Agreement

Primary category agreement was the main measure of annotation reliability because every review must have exactly one primary category.

The assessment compared the primary categories assigned independently by Annotator A and Annotator B.

### 3.1 Primary Category Results

| Assessment measure | Result |
|---|---:|
| Total reviews assessed | 120 |
| Reviews with matching primary categories | 106 |
| Primary category disagreements | 14 |
| Percentage agreement | 88.33% |
| Cohen's Kappa | 0.804 |

**Interpretation**

The primary category assessment achieved a percentage agreement of **88.33%**, meaning that the two annotators assigned the same primary category to 106 out of the 120 reviews assessed.

Cohen's Kappa was **0.804**, indicating strong agreement beyond what would be expected by chance. This suggests that the annotators applied the agreed category definitions and annotation guidelines consistently across most of the reviewed cases.

Although some disagreements were identified, the results indicated that the annotation process had a good level of consistency and provided a reasonable foundation for preparing the labelled dataset for supervised machine learning.

The 14 disagreements were examined further using the primary category disagreement log to determine the final labels.

### 3.2 Primary Category Confusion Matrix

The following confusion matrix compares the primary categories assigned by Annotator A (rows) against those assigned by Annotator B (columns).

This matrix represents the original category framework used during the independent annotation assessment, before the subsequent category consolidation.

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

**Interpretation**

The diagonal values represent reviews where both annotators assigned the same primary category, while values outside the diagonal represent disagreements.

The matrix shows 106 matching classifications and 14 disagreements across the 120 reviews assessed.

POSITIVE_EXPERIENCE had the highest number of matching classifications, with 72 agreements. Disagreements were particularly noticeable between OTHER / UNCLEAR and APP_PERFORMANCE, suggesting that some vague or broadly negative reviews required closer examination when distinguishing them from specific application performance issues.

The disagreement cases were examined against the original review text and the agreed annotation guidelines. The matrix is retained as a record of the initial inter-annotator assessment and is not intended to represent the final consolidated category framework.

## 4. Secondary Category Agreement

Secondary categories are optional and are assigned only when a review communicates an additional distinct issue alongside the primary issue.

For this reason, secondary category agreement was examined separately from primary category agreement.

Missing secondary category values were treated as the absence of an additional category rather than automatically being considered annotation errors.

### 4.1 Secondary Category Results

| Assessment measure | Result |
|---|---:|
| Total reviews assessed | 120 |
| Matching secondary annotations | 110 |
| Secondary category disagreements | 10 |
| Secondary category agreement | 91.67% |

**Interpretation**

The secondary category assessment achieved an agreement rate of **91.67%**, with both annotators assigning matching secondary category labels to 110 out of the 120 reviews assessed.

Of the 10 disagreements identified, **9 cases (90%)** occurred where one annotator assigned a secondary category while the other left the field blank. The remaining **1 case (10%)** involved both annotators assigning a secondary category but selecting different categories.

This indicates that most disagreements arose from differences in deciding whether a review communicated an additional distinct issue, rather than differences in identifying the specific secondary category.

Since secondary categories are optional, these differences do not automatically indicate incorrect annotation. However, they highlight the importance of consistently applying the guidelines when deciding whether an additional issue warrants a secondary label.

The identified disagreements were reviewed and resolved using the agreed annotation guidelines.

### 4.2 Secondary Category Disagreement Analysis

The secondary category disagreements were extracted into a separate disagreement log for manual review.

The review process considered:

- Whether the review genuinely communicated a second distinct issue.
- Whether one annotator assigned a secondary category unnecessarily.
- Whether both annotators identified an additional issue but selected different categories.
- Whether the original category definitions provided sufficient guidance for assigning secondary labels.

A blank secondary category was retained when the review communicated only one identifiable issue.

## 5. Disagreement Identification and Resolution

Disagreements were identified by comparing the independent annotations using the review ID.

The identified disagreements were reviewed and resolved through a group discussion involving four project team members. The team examined the original review text, compared the annotators' assigned categories and applied the agreed annotation guidelines to determine the final classifications.

Separate disagreement logs were maintained for primary and secondary category disagreements.

### 5.1 Primary Category Disagreements

A total of 14 primary category disagreements were identified.

Each disagreement was reviewed against the agreed annotation guidelines.

The team discussed the evidence in the original review and determined the most appropriate final primary category.

### 5.2 Secondary Category Disagreements

A total of 10 secondary category disagreements were identified.

These cases were reviewed separately because secondary categories are optional.

The review determined whether an additional category was justified or whether the secondary category should remain blank.

### 5.3 Disagreement Resolution Principles

The following principles guided the resolution process:

1. The original review text was the primary source of evidence.
2. The agreed category definitions and decision rules were followed.
3. Annotators did not infer issues that were not communicated by the customer.
4. Secondary categories were retained only when a distinct additional issue was present.
5. Final decisions and explanations were recorded in the disagreement logs.
6. Recurring disagreements were used to identify areas where the annotation guidelines required clarification.
7. Final disagreement resolutions were agreed upon through group discussion involving four project team members.

## 6. Second Manual Review of the Remaining 1,080 Reviews

Following the inter-annotator quality assessment and reconciliation of the 120-review sample, a second manual review was conducted on the remaining 1,080 reviews.

The purpose of this review was to extend quality control beyond the sample used for calculating inter-annotator agreement and to identify and correct annotation errors across the wider dataset.

The review involved examining the assigned primary and secondary categories against the original customer review text and the established annotation guidelines.

Particular attention was given to:

- Incorrect primary category assignments.
- Inconsistent application of category definitions.
- Reviews that communicated multiple distinct issues.
- Inappropriate or unnecessary secondary category assignments.
- Ambiguous reviews requiring closer interpretation.
- Consistency in classifying similar customer complaints across the three banking applications.

Where errors or inconsistencies were identified, the relevant category assignments were corrected.

The second review was an additional manual quality-control exercise. It was distinct from the two-annotator agreement assessment and was not used to calculate the percentage agreement or Cohen's Kappa reported in Sections 3 and 4.

After the second review, the 1,080 reviewed records were incorporated into the final annotation dataset alongside the 120-review quality assessment sample.

This resulted in a dataset of **1,200 manually reviewed and labelled customer reviews**.

The additional review improved the consistency of the annotations and strengthened the dataset's suitability for subsequent exploratory analysis and supervised machine learning.

## 7. Category Consolidation and Refinement

Following the annotation review, the category framework was refined to improve consistency and ensure that the final categories were sufficiently represented in the dataset.

### 7.1 Consolidation of FEES_CHARGES into TRANSACTION_ISSUES

During the review of the annotated dataset, only **four reviews** were assigned the standalone FEES_CHARGES category.

Given the small number of reviews in this category and its conceptual overlap with transaction-related complaints, maintaining it as a separate classification was not considered necessary.

The category was therefore consolidated into TRANSACTION_ISSUES.

Fee-related complaints, including concerns about transaction charges and other banking fees, are now classified under TRANSACTION_ISSUES.

This decision was made to:

- Reduce fragmentation among closely related complaint categories.
- Avoid maintaining a separate category represented by only four reviews.
- Improve consistency when classifying fee-related and other transaction-related complaints.
- Provide a more practical category structure for supervised machine learning.

The consolidation was applied to both primary and secondary category assignments.

The four reviews previously assigned FEES_CHARGES were transferred to TRANSACTION_ISSUES rather than discarded.

The final annotation framework therefore contains **seven primary categories**:

1. LOGIN_AUTHENTICATION
2. APP_PERFORMANCE
3. TRANSACTION_ISSUES
4. CUSTOMER_SUPPORT
5. SERVICE_LIMITATIONS
6. POSITIVE_EXPERIENCE
7. OTHER / UNCLEAR

The original FEES_CHARGES category is retained in the historical annotation and reconciliation records where necessary for traceability, but it is no longer used as a standalone category in the final labelled dataset.

## 8. Common Sources of Disagreement

The following areas were examined during disagreement resolution and the subsequent manual review.

| Potential source | Description |
|---|---|
| Overlapping categories | Reviews that appear to fit more than one category, particularly APP_PERFORMANCE, TRANSACTION_ISSUES and SERVICE_LIMITATIONS. |
| Multiple issues | Reviews communicating more than one problem, making primary and secondary category selection difficult. |
| Ambiguous wording | Reviews that do not clearly explain the customer's experience. |
| Kenyan language variations | Sheng, Kiswahili, code-switching, abbreviations and locally understood expressions. |
| Optional secondary labels | Differences in deciding whether a review contains an additional distinct issue. |
| Fee-related complaints | The small number of standalone FEES_CHARGES labels and their overlap with transaction-related complaints, leading to category consolidation. |

These areas informed the review of the annotation guidelines and the refinement of the final category framework.

## 9. Annotation Quality Improvements

The findings from the assessment informed improvements to the annotation process.

The following measures were implemented:

- Reviewing and resolving the primary and secondary category disagreements.
- Conducting a second manual review of the remaining 1,080 reviews.
- Correcting annotation errors and inconsistencies identified during the second review.
- Clarifying category boundaries where overlapping classifications occurred.
- Consolidating FEES_CHARGES into TRANSACTION_ISSUES due to the small number of reviews assigned to the standalone category.
- Reinforcing the distinction between technical application problems and failed transactions.
- Improving guidance on when secondary categories should be assigned.
- Documenting recurring Sheng and code-switching expressions that require contextual interpretation.
- Applying the final seven-category framework consistently across the labelled dataset.

The final annotation decisions were preserved in the reconciled annotation workbook to support traceability and prevent subsequent processing from overwriting manual corrections.

## 10. Assessment Conclusion

The annotation quality assessment evaluated the consistency of the manual labelling process and informed improvements to the final labelled dataset.

The initial inter-annotator assessment of 120 reviews achieved **88.33% primary category agreement** and a **Cohen's Kappa of 0.804**. Secondary category agreement was **91.67%**.

All identified disagreements were reviewed and resolved through group discussion involving four project team members. The remaining 1,080 reviews subsequently underwent a second manual review, during which annotation errors and inconsistencies were corrected.

The annotation framework was also refined by merging the four reviews assigned to FEES_CHARGES into TRANSACTION_ISSUES. This resulted in a final framework of seven primary categories.

The completed process produced a reconciled dataset of **1,200 manually reviewed and labelled customer reviews**.

These quality-control and category-refinement activities provide a more consistent foundation for subsequent exploratory data analysis, supervised machine learning model development and evaluation.

---

## 11. Supporting Project Artefacts

The following files support the annotation quality assessment and reconciliation process.

| Artefact | Description |
|---|---|
| `annotation_guidelines_and_category_definitions.md` | Defines the annotation categories, instructions and decision rules, including the final category consolidation. |
| `quality_assessment_annotater_A.xlsx` | Independent annotation workbook for Annotator A. |
| `quality_assessment_annotater_B.xlsx` | Independent annotation workbook for Annotator B. |
| `disagreements_log.xlsx` | Records primary category disagreements and their resolutions. |
| `secondary_category_disagreement_log.xlsx` | Records secondary category disagreements and their resolutions. |
| `06_manual_annotation.ipynb` | Contains the manual annotation, reconciliation, verification and export workflow. |
| `kenyan_banking_reviews_annotation_reconciled.xlsx` | Contains the final reconciled dataset of 1,200 annotated reviews. |
| `annotation_reconciliation_report.xlsx` | Provides a summary of reconciliation decisions and supporting details. |
