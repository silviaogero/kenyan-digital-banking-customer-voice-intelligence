# Google Play Store Review Annotation Guidelines and Category Definitions

**Project:** Kenyan Digital Banking Customer Voice Intelligence

**Dataset:** Google Play Store reviews from Equity Mobile, KCB Mobile and MCo-opCash Retail

---

## 1. Purpose of This Guide

This document provides standardised instructions for annotating Google Play Store reviews collected from the selected Kenyan digital banking applications.

The purpose of annotation is to identify the main issue, experience or feedback communicated by each customer. Consistent categorisation supports the development of a supervised machine learning model that can automatically classify customer feedback into actionable categories.

All annotators must follow these guidelines to minimise subjective interpretation and improve consistency across the dataset.

## 2. Annotation Task

Read each review carefully and assign one primary category that best represents its main message.

Use the customer's actual words as evidence. Do not assume facts, causes or circumstances that are not explicitly stated.

Each review must have:

- **One primary category:** The main issue or experience communicated by the customer. This is the target variable for the classification model.
- **One optional secondary category:** An additional category may be assigned when the review clearly communicates a separate, meaningful issue alongside the primary issue.

Only assign a secondary category when it adds useful information. Do not use it simply because a review contains multiple keywords, emotions or related expressions.

If a review communicates only one identifiable issue, leave the secondary category blank.

**Important:** Every review must have a primary category. A secondary category is optional and should not be forced.

The final annotation framework consists of **seven categories**. The former FEES_CHARGES category has been consolidated into TRANSACTION_ISSUES.

## 3. Category Definitions

The project uses seven primary categories. Category names must remain consistent across the annotation workbook, dataset and modelling workflow.

### 3.1 LOGIN_AUTHENTICATION

Use this category when the review primarily concerns accessing or verifying a customer's banking account.

**Includes:**

- Incorrect or rejected PINs and passwords.
- Login failures.
- OTP and verification problems.
- Biometric authentication issues.
- Account access problems related to authentication.
- Repeated login attempts or authentication failures.

**Example:**

> "I enter the correct PIN but the app keeps rejecting it."

**Do not use when:**

- The bank has deliberately restricted an account or service for reasons unrelated to authentication. Consider SERVICE_LIMITATIONS.
- The application crashes or freezes before the customer can complete the login process. Consider APP_PERFORMANCE.

### 3.2 APP_PERFORMANCE

Use this category when the review primarily concerns the technical functioning, responsiveness, usability or interface of the application.

**Includes:**

- Application crashes and freezing.
- Slow loading and poor responsiveness.
- Technical errors caused by the application.
- Application downtime or instability.
- Difficult navigation or confusing layouts.
- Poor interface design or difficulty locating options within the application.

**Examples:**

> "The app freezes every time I try to open it."

> "The new layout is confusing and I cannot find the services I need."

**Do not use when:**

- A payment fails, remains pending or money is missing. Consider TRANSACTION_ISSUES.
- A feature or banking service is unavailable because the bank does not offer or support it. Consider SERVICE_LIMITATIONS.

### 3.3 TRANSACTION_ISSUES

Use this category when the review primarily concerns a financial transaction, payment, transfer or the charges associated with using transaction services.

This category also includes fee-related complaints that were previously classified under the standalone FEES_CHARGES category.

**Includes:**

- Failed transfers and payments.
- Pending or delayed transactions.
- Money deducted but not received by the intended recipient.
- Reversed or incorrect transactions.
- Missing funds after a transaction.
- Incorrect transaction amounts or transaction processing errors.
- Complaints about transaction fees and charges.
- Unexpected transaction charges.
- Complaints about expensive money transfers or payment services.
- Other fee-related concerns associated with banking transactions.

**Examples:**

> "Money was deducted from my account but the recipient has not received it."

> "Why am I being charged so much for sending money?"

> "The transaction charges are too high."

**Important decision rule:**

Fee-related complaints are classified under TRANSACTION_ISSUES because the standalone FEES_CHARGES category was consolidated into this category.

Distinguish between a fee and an unsuccessful transaction:

- A complaint about the cost of a transaction or an explicitly identified service fee belongs to TRANSACTION_ISSUES.
- Money deducted during an unsuccessful transaction, without the customer identifying it as a fee, also belongs to TRANSACTION_ISSUES.

**Do not use when:**

- The transaction is successful but the application is generally slow or unresponsive. Consider APP_PERFORMANCE.
- The review concerns a banking feature or service that is unavailable or unsupported. Consider SERVICE_LIMITATIONS.

### 3.4 CUSTOMER_SUPPORT

Use this category when the review primarily concerns assistance, guidance, communication or support provided by the bank or its customer service channels.

**Includes:**

- Unanswered calls, emails or messages.
- Unhelpful, rude or unprofessional customer service.
- Delayed responses from customer support.
- Unresolved complaints or requests for assistance.
- Requests for instructions on how to use banking services or application features.
- Lack of clear guidance or customer education.
- Positive experiences with customer service.

**Examples:**

> "I have called customer care several times and nobody has helped."

> "Please explain how I can register for mobile banking."

**Important decision rule:**

A customer does not need to have contacted customer care for a review to qualify as CUSTOMER_SUPPORT. A request for guidance or instructions also belongs here.

However, when a review describes an underlying technical, transaction or service problem, classify that problem as the primary category if it is the main focus. CUSTOMER_SUPPORT may be used as a secondary category when the review also clearly describes an issue with assistance.

### 3.5 SERVICE_LIMITATIONS

Use this category when the review primarily concerns unavailable services, missing banking capabilities, unsupported activities or restrictions imposed by the bank or its service policies.

**Includes:**

- Banking services that are not available through the application.
- Missing features or functionality.
- Restrictions on account or service eligibility.
- Banking activities that cannot be performed because the service does not support them.
- Geographical or network-related restrictions imposed by the service.
- Transaction or service limits.
- Unsupported integrations or banking options.

**Examples:**

> "The app does not give me an option to download my bank statement."

> "I cannot use mobile banking outside Kenya because the service only works with my Safaricom line."

**Important decision rule:**

Distinguish between a service limitation and a technical malfunction.

- If the service or feature is not offered, supported or available to the customer, use SERVICE_LIMITATIONS.
- If the feature should work but the application crashes, freezes or produces a technical error, use APP_PERFORMANCE.
- If a supported transaction fails or remains pending, use TRANSACTION_ISSUES.

### 3.6 POSITIVE_EXPERIENCE

Use this category when the review communicates clear satisfaction or positive feedback about the application or banking service without identifying a specific complaint as its main message.

**Includes:**

- General satisfaction with the application.
- Praise for ease of use.
- Positive feedback about speed and reliability.
- Appreciation of available services.
- General recommendations or expressions of satisfaction.

**Example:**

> "The app is easy to use and transfers are very fast."

**Do not use when:**

- The review contains polite wording but communicates a complaint.
- The review praises one aspect but primarily describes a specific problem. Classify the specific problem as the primary category.

### 3.7 OTHER / UNCLEAR

Use this category when the review communicates an identifiable banking or application-related issue, experience or opinion that does not fit any of the defined categories, or when the review does not provide enough meaningful information to identify the issue or experience being communicated.

**Includes:**

- General complaints about the bank that do not identify a specific issue covered by the taxonomy.
- Feedback about an aspect of the banking service outside the defined categories.
- Suggestions or opinions that cannot reasonably be classified under the existing categories.
- Extremely vague comments.
- Unintelligible or meaningless text.
- Reviews without sufficient context to identify a specific banking or application experience.
- Statements that express emotion without explaining what happened.

**Examples:**

> "The bank needs to improve its communication with customers about its general banking policies."

> "This bank is something else."

> "Terrible."

**Important decision rule:**

Do not use OTHER / UNCLEAR simply because a review contains Sheng, Kiswahili, informal language, abbreviations, spelling variations or emojis. First attempt to understand the customer's message in context.

Use this category only when the feedback genuinely falls outside the defined categories or cannot reasonably be interpreted.

## 4. Annotation Procedure

Follow these steps for every review:

1. Read the entire review before selecting a category.
2. Identify the main issue, experience or message communicated by the customer.
3. Determine which category best represents that main message.
4. Select one primary category from the available Excel dropdown list.
5. If the review clearly communicates another distinct issue, consider assigning an optional secondary category.
6. If the review contains multiple issues, prioritise the issue receiving the greatest emphasis or the issue most central to the customer's message.
7. If the review does not fit any defined category but communicates an identifiable issue, or if there is insufficient information to identify the issue, use OTHER / UNCLEAR.
8. Add a brief annotation note for difficult or borderline cases where an explanation would help future reviewers.

## 5. Important Decision Rules

### 5.1 One Primary Category Per Review

Every review must have exactly one primary category.

Secondary categories are optional and should only be used when a separate, meaningful issue is clearly present.

### 5.2 Classify the Issue, Not the Emotion

Angry, frustrated or polite wording does not automatically determine the category.

For example, an angry complaint about a failed transfer is TRANSACTION_ISSUES, not CUSTOMER_SUPPORT, unless the main complaint concerns the assistance received.

### 5.3 Separate Application Problems from Transaction Problems

- An application that crashes, freezes or loads slowly: APP_PERFORMANCE.
- A payment that fails, remains pending or goes missing: TRANSACTION_ISSUES.

### 5.4 Classify Fee-Related Complaints under TRANSACTION_ISSUES

The former FEES_CHARGES category has been consolidated into TRANSACTION_ISSUES.

- A complaint about the amount charged for a transaction or banking service: TRANSACTION_ISSUES.
- An explicitly identified transaction fee or service charge: TRANSACTION_ISSUES.
- Money deducted during an unsuccessful transaction without evidence that the deduction was a fee: TRANSACTION_ISSUES.

Do not create or assign FEES_CHARGES as a standalone category.

### 5.5 Separate Service Limitations from Technical Problems

- A service or feature that is unavailable, unsupported or restricted: SERVICE_LIMITATIONS.
- A feature that should work but fails because of an application malfunction: APP_PERFORMANCE.

### 5.6 Identify the Underlying Issue Before Considering Customer Support

If a customer complains about a failed transaction and also mentions that customer care has not responded, identify the main complaint first.

For example:

- Primary: TRANSACTION_ISSUES.
- Secondary: CUSTOMER_SUPPORT.

If the review is mainly about the bank failing to provide assistance, CUSTOMER_SUPPORT should be primary.

### 5.7 Do Not Infer Causes

Use only information explicitly provided in the review.

For example, a failed transfer should be classified as TRANSACTION_ISSUES unless the customer specifically identifies another problem as the main issue.

### 5.8 Consider Kenyan Language Variations

Reviews may contain:

- English.
- Kiswahili.
- Sheng.
- Informal abbreviations and spelling variations.
- Code-switching between English, Kiswahili and Sheng.
- Emojis and locally understood expressions.

Do not automatically classify a review as OTHER / UNCLEAR because it contains informal language or unfamiliar spelling.

Interpret the message in context. Where a phrase is ambiguous, seek clarification from another annotator familiar with the expression before making a final decision.

Do not translate or rewrite the original review during annotation.

### 5.9 Preserve the Original Review

Do not edit, rewrite, correct spelling or remove emojis from the original review text in the annotation workbook.

### 5.10 Record Difficult Decisions

Where a review is difficult to classify, record a short explanation in the annotation notes field.

Examples of cases worth documenting:

- Overlapping categories.
- Unclear distinction between a service restriction and a technical problem.
- Ambiguous Kenyan expressions.
- Reviews containing multiple unrelated complaints.

## 6. Quick Category Comparison

| Category | Main subject | Quick clue |
|---|---|---|
| LOGIN_AUTHENTICATION | Accessing or verifying an account | PIN, OTP, password, login |
| APP_PERFORMANCE | Application functioning and usability | Crash, freeze, slow, navigation |
| TRANSACTION_ISSUES | Payments, transfers and transaction charges | Failed, pending, missing money, fees, charges |
| CUSTOMER_SUPPORT | Assistance and customer service | No response, guidance, unresolved complaint |
| SERVICE_LIMITATIONS | Unavailable or restricted services | Missing feature, unsupported service, limit |
| POSITIVE_EXPERIENCE | General positive feedback | Easy, reliable, satisfied |
| OTHER / UNCLEAR | Feedback outside the taxonomy or insufficient information | Unclassified, vague, unintelligible, insufficient context |

## 7. Quality Control and Consistency

To improve annotation reliability:

1. All annotators must use the same version of this guide.
2. Annotators should classify reviews independently and avoid discussing individual labels before completing independent annotation exercises.
3. Difficult cases should be documented for team review.
4. Where annotators disagree, compare the review against the category definitions and decision rules.
5. Agree on a final category and document the reason for the resolution.
6. If a recurring disagreement reveals a gap in the guide, document the clarification and apply it consistently to similar reviews.
7. A subset of annotated reviews should be independently reviewed by a second annotator to assess annotation agreement.

## 8. Quality Check Before Submitting

Before submitting an annotated workbook, confirm that:

- Every review has exactly one primary category.
- Secondary categories are used only when an additional distinct issue is present.
- The selected category reflects the main message of the review.
- OTHER / UNCLEAR has not been used when a defined category clearly applies, or simply because a review contains informal language, Sheng or spelling mistakes.
- Fee-related complaints are classified under TRANSACTION_ISSUES.
- FEES_CHARGES is not used as a standalone category.
- Difficult decisions have a short explanatory note where necessary.
- The original review text has not been edited or rewritten.
- All selected categories match the agreed category names and Excel dropdown options.

## 9. Team Agreement and Disagreement Resolution

If annotators disagree on a review:

1. Each annotator should first explain the category selected and the evidence supporting that decision.
2. Refer to the definitions and decision rules in this guide.
3. Identify whether the disagreement arises from overlapping categories, ambiguous wording, missing context or different interpretations.
4. Agree on the most appropriate final primary category.
5. Record the disagreement, final decision and reason for resolution in the disagreement log.
6. If the case reveals a recurring ambiguity, document a clarification and apply it consistently to subsequent reviews.

For secondary categories, remember that a blank value is valid when no distinct additional issue is present. Annotators should not assign a secondary category simply to make their annotations match.

The objective is not to force agreement without justification, but to establish consistent, evidence-based decisions that can be applied across the entire dataset.

---

**Team Principle:** Every annotation should be based on the customer's actual message, not the annotator's assumptions or personal interpretation of the bank's services.