# KBA survey and Google Play reviews: comparative insights

Source analysis: `notebooks/02_kba_data_extraction.ipynb` (sections 3 to 10). Data: `data/processed/kba_*.csv`.
Every KBA figure below comes from the Kenya Bankers Association Customer Satisfaction Survey Report 2024 and keeps its report page number in `kba_indicators.csv`.

## 1. What is being compared

| | KBA survey | Google Play reviews |
|---|---|---|
| Who | Bank customers who answered a survey | People who chose to review one banking app |
| What is rated | Banking overall (branches, agents, ATMs, app, support) | One mobile app: Equity Mobile, KCB Mobile or MCo-opCash |
| How collected | Online survey shared by KBA member banks (37,471 responses in 2024) | Public reviews, 16,693 collected; 1,200 hand-labelled |
| Banks | Not named, apart from a top-three ranking | Three banks |
| Scale | Five-level rating, multiple-answer questions, NPS | 1 to 5 stars plus free text labelled into 7 categories |
| Time | Survey year 2024 | 1 November 2024 to 12 November 2026 |

The two sources describe different people and different things. They are placed side by side to give context, never merged, and no figure from one is treated as equal to a figure from the other.

## 2. Findings from the survey

- **Satisfaction is high but slipped.** 93.3% rated their bank Good or better in 2024 (98.1% in 2023). Very Good or better fell from 89.0% to 80.6%, while Excellent stayed at about 52%. Average or worse rose from 1.8% to 6.7%.
- **Loyalty improved.** Promoters 58.1% (54.8% in 2023), detractors 14.2% (17.1%), reported NPS 44.0 (37.7).
- **Channels.** Mobile banking/USSD/app has the top ranking score (6.04), just ahead of bank branches (6.01). The contact centre scores lowest (1.71). Mobile banking is also the service most often named as needing better accessibility (55.47%).
- **Switching.** The top reasons are poor customer service (47.3%) and high fees and charges (46.0%); both sources in the report agree on these. Inconvenient mobile or digital banking is reported between 32.8% and 42.5% depending on whether the report's text or chart is used.
- **Complaint handling.** 75.44% said complaints were always resolved within two days in 2024 (65.41% in the 2023 chart; 66.4% in the 2023 text). Rarely and never together are 8.31%.
- **Respondents.** Younger and urban: 72.3% under 46; Nairobi is 36.88% of respondents. Women 36.55%.
- **The three banks.** KCB ranked first and Equity third for overall customer experience (p. 18). The Co-operative Bank is not in the extracted top-three list; lower-tier rankings were not extracted.

## 3. Patterns in the reviews

- Equity Mobile: 10,600 reviews, mean rating 4.32, 82.83% four or five stars, 12.23% one or two stars.
- KCB Mobile: 5,493 reviews, mean 3.62, 63.50% four or five stars, 30.46% one or two stars.
- MCo-opCash: 600 reviews, mean 2.48, 34.33% four or five stars, 62.50% one or two stars.
- In the 1,200 labelled reviews, 446 describe a problem. App performance is 44.84% of those, login and authentication 32.29%, service limitations 11.88%, transaction issues 6.28% and customer support 4.71%.

## 4. Side-by-side reading

| Topic | Survey | Reviews | Reading |
|---|---|---|---|
| Overall satisfaction | 93.3% Good or better | Positive share ranges from 34.33% to 82.83% by app | Most customers are positive in both, but the reviews show large differences between apps that the survey cannot show |
| Digital experience | Inconvenient mobile banking is a major switching reason (32.8% to 42.5%) | App performance plus login is 77.13% of reported problems | Both point to the digital channel as a main source of friction; the numbers measure different things |
| Customer service | Top switching reason (47.3%) | Customer support is 4.71% of reported problems | Not contradictory: the survey covers all banking including branches and contact centres, while app reviews mostly describe the app |
| Fees | Second switching reason (46.0%) | Too rare in labelled reviews to keep as a category | Absence from the reviews says nothing about how much fees matter |
| Security | Security concerns 29.0% to 32.67% | Login problems 32.29% of reported problems | Weak match: reviews describe access and authentication failures, not security worries |

The mapping from each switching reason to the closest review category is the analyst's judgement, with a stated strength of match for each; see section 10.2 of the notebook.

## 5. What this means for Sauti Insights

1. App performance and login problems are sensible categories to prioritise, because the survey shows digital convenience is a major reason customers give for switching banks.
2. Customer support stays a separate category even though it is small in app reviews, because it is the top switching reason in the survey.
3. Fees and transparency are worth watching even though few reviews mention them.
4. The survey figures (93.3% Good or better, NPS 44.0) can be shown as industry context in the app, labelled as "KBA survey 2024, all banking customers". They must not be shown as targets or benchmarks for an individual app's review scores.
5. Where the report contradicts itself, show a range, not a single value.

## 6. Limitations

- Chart values were read by eye from rendered report pages and are marked `manual_visual`.
- Nine narrative figures differ from their charts (switching factors on pages 24 and 25, the 2023 complaint resolution figure, the Payment Processing / Loan Applications label, and the 2023 unable-to-use-independently base). Both values are kept, with notes.
- The survey has no results by bank or app, so it cannot rate Equity Mobile, KCB Mobile or MCo-opCash.
- It is an online survey shared by banks, so people without internet access or bank contact are unlikely to be included.
- Reviewers choose to write. The labelled sample is 1,200 of 16,693 reviews, so complaint shares describe that sample only.
- The survey is from 2024 and the reviews run to November 2026.
- Lower-tier bank rankings were not extracted.
