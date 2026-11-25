## Tableau Dashboards

### Overview

This directory contains interactive Tableau dashboards developed to visualize, explore, and communicate findings from the project's Exploratory Data Analysis (EDA)

The dashboards provide insights into customer satisfaction trends, recurring complaints, and the relationship between numerical customer ratings and written banking experiences across Kenyan digital banking applications

The visualizations are designed to communicate key findings, identify recurring customer experience challenges, and support data-driven recommendations

**[Explore the Interactive Dashboards on Tableau Public](https://public.tableau.com/app/profile/kevin.ngunjiri/viz/KenyanDigitalBankingCustomerVoiceIntelligence/DB1-CustomerSatisfactionAnalysis)**

The dashboards cover:

1. **Customer Satisfaction Trends** – EDA 1
2. **Customer Complaints Analysis** – EDA 2
3. **Customer Ratings and Review Relationships** – EDA 3

### Dashboards

#### 1. Customer Satisfaction Trends (EDA 1)

**Business Question:** How have customer complaints and satisfaction changed over time?

Examines customer satisfaction patterns and changes in review activity over time

Key visualizations:
- Monthly customer review volume by banking application.
- Average customer ratings over time.
- Trends in negative customer feedback.
- Customer satisfaction distribution by application.
- Average ratings across application versions.

#### 2. Customer Complaints Analysis (EDA 2)

**Business Question:** What are the most frequently reported customer issues, and how do they differ across the three mobile banking applications?

Identifies recurring customer complaints and compares issue distributions across the banking applications

Key visualizations:
- Overall distribution of annotated review categories
- Frequency of reported customer complaints
- Comparison of positive experiences and reported problems
- Distribution of issue categories across banking applications

### 3. Customer Ratings and Review Relationships (EDA 3)

**Business Question:** What kind of relationship exists between customer ratings and issues expressed in written reviews?

Investigates how numerical customer ratings align with written customer experiences and issue classifications

Key visualizations:
- Average customer ratings by issue category
- Rating distribution across issue categories
- Percentage of negative ratings by issue category
- Comparison of written experience categories and numerical rating groups
- Potential inconsistencies between written feedback and numerical ratings

## Data Sources

The dashboards use processed datasets generated during the project's EDA and data preparation stages

**Data location:** `data/processed/`

## Datasets Used

| Dataset | Description |
|---|---|
| `eda_q1_cleaned_reviews.csv` | Cleaned customer reviews used for satisfaction analysis |
| `eda_q1_monthly_trends.csv` | Aggregated monthly review and satisfaction metrics |
| `eda_q2_cleaned_annotations.csv` | Annotated customer reviews used for complaint analysis |
| `eda_q2_category_by_app_summary.csv` | Aggregated issue category distribution by application |
| `eda_q3_cleaned_ratings.csv` | Cleaned reviews containing numerical ratings and issue classifications |
| `eda_q3_category_rating_summary.csv` | Aggregated rating statistics by issue category |

## Directory Structure

```text
tableau/
├── workbooks/
│   └── kenyan_digital_banking_customer_voice.twbx
│
├── exports/
│   ├── db1_customer_satisfaction/
│   ├── db2_customer_complaints/
│   └── db3_ratings_relationships/
│
└── README.md
```

### Directory Contents

- **workbooks/** – Contains the packaged Tableau workbook with the three interactive dashboards
- **exports/** – Contains exported dashboard files, these are images of the dashboard files, organized by EDA question
- **README.md** – Provides documentation of the Tableau dashboards, data sources, and project structure

### Accessing the Dashboards

1. Navigate to the `workbooks/` directory
2. Open `kenyan_digital_banking_customer_voice.twbx` using Tableau Desktop or Tableau Public
3. Navigate between the three dashboard tabs to explore the visualizations
4. Use available filters and interactive features to explore the findings

Exported dashboard previews are available in the respective subdirectories under `exports/`

## Development Information

**Development Branch:** `ft-tableau-dashboard`

**Visualization Tool:** Tableau Public

