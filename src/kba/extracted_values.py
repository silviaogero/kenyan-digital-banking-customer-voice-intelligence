"""Values transcribed from the KBA Banking Customer Satisfaction Survey Report 2024.

Every entry keeps the PDF page it came from. Chart values were read from the rendered page images;
narrative values were copied from the report text together with the sentence they came from.
Where the narrative and a chart on another page disagree, both are kept and the difference is
recorded in the notes. Nothing here is estimated.
"""

CHART_PAGES = [
    {
        "page": 15,
        "chart_name": 'Age Distribution of Respondents',
        "unit": 'percentage',
        "extraction_method": 'manual_visual',
        "records": [
            {'category': 'Under 18 Years', 'year': 2024, 'value': 0.1},
            {'category': 'Under 18 Years', 'year': 2023, 'value': 0.2},
            {'category': '18-25 Years', 'year': 2024, 'value': 10.3},
            {'category': '18-25 Years', 'year': 2023, 'value': 13.8},
            {'category': '26-35 Years', 'year': 2024, 'value': 35.0},
            {'category': '26-35 Years', 'year': 2023, 'value': 38.2},
            {'category': '36-45 Years', 'year': 2024, 'value': 27.0},
            {'category': '36-45 Years', 'year': 2023, 'value': 25.3},
            {'category': '46-55 Years', 'year': 2024, 'value': 16.2},
            {'category': '46-55 Years', 'year': 2023, 'value': 13.7},
            {'category': '56-65 Years', 'year': 2024, 'value': 7.9},
            {'category': '56-65 Years', 'year': 2023, 'value': 6.3},
            {'category': '65+ Years', 'year': 2024, 'value': 3.4},
            {'category': '65+ Years', 'year': 2023, 'value': 2.7},
        ],
    },
    {
        "page": 16,
        "chart_name": 'Gender Distribution of Respondents',
        "unit": 'percentage',
        "extraction_method": 'manual_visual',
        "records": [
            {'category': 'Male', 'year': 2022, 'value': 65.6},
            {'category': 'Female', 'year': 2022, 'value': 34.4},
            {'category': 'Male', 'year': 2023, 'value': 66.75},
            {'category': 'Female', 'year': 2023, 'value': 33.25},
            {'category': 'Male', 'year': 2024, 'value': 62.89, 'notes': '2024 gender percentages sum to 99.44%, not 100%.'},
            {'category': 'Female', 'year': 2024, 'value': 36.55, 'notes': '2024 gender percentages sum to 99.44%, not 100%.'},
        ],
    },
    {
        "page": 17,
        "chart_name": 'Number of Banks Used by Respondents',
        "unit": 'percentage',
        "extraction_method": 'manual_visual',
        "records": [
            {'category': 'One Bank', 'year': 2024, 'value': 36.72},
            {'category': 'One Bank', 'year': 2023, 'value': 37.42},
            {'category': '2-3 Banks', 'year': 2024, 'value': 49.5},
            {'category': '2-3 Banks', 'year': 2023, 'value': 53.2},
            {'category': '2-3 Banks', 'year': 2022, 'value': 48.2},
            {'category': '4-5 Banks', 'year': 2024, 'value': 11.82},
            {'category': '4-5 Banks', 'year': 2023, 'value': 8.15},
            {'category': '4-5 Banks', 'year': 2022, 'value': 5.8},
            {'category': '6+ Banks', 'year': 2024, 'value': 1.96},
            {'category': '6+ Banks', 'year': 2023, 'value': 1.22},
        ],
    },
    {
        "page": 19,
        "chart_name": 'Overall Customer Satisfaction',
        "unit": 'percentage',
        "extraction_method": 'manual_visual',
        "records": [
            {'category': 'Very Poor', 'year': 2024, 'value': 2.1},
            {'category': 'Very Poor', 'year': 2023, 'value': 0.7},
            {'category': 'Average', 'year': 2024, 'value': 4.6},
            {'category': 'Average', 'year': 2023, 'value': 1.1},
            {'category': 'Good', 'year': 2024, 'value': 12.7},
            {'category': 'Good', 'year': 2023, 'value': 9.1},
            {'category': 'Very Good', 'year': 2024, 'value': 28.8},
            {'category': 'Very Good', 'year': 2023, 'value': 37.4},
            {'category': 'Excellent', 'year': 2024, 'value': 51.8},
            {'category': 'Excellent', 'year': 2023, 'value': 51.6},
        ],
    },
    {
        "page": 22,
        "chart_name": 'Customer Ranking of Preferred Banking Channels',
        "unit": 'score',
        "extraction_method": 'manual_visual',
        "records": [
            {'category': 'Bank Agent/Agency Banking', 'year': 2024, 'value': 5.85},
            {'category': 'Bank Branch', 'year': 2024, 'value': 6.01},
            {'category': 'ATM', 'year': 2024, 'value': 5.41},
            {'category': 'Mobile Banking/USSD/App', 'year': 2024, 'value': 6.04},
            {'category': 'Internet/Online Banking', 'year': 2024, 'value': 5.08},
            {'category': 'Cash/Machine Deposit', 'year': 2024, 'value': 3.15},
            {'category': 'Cash Payment/PoS', 'year': 2024, 'value': 2.75},
            {'category': 'Contact Centre', 'year': 2024, 'value': 1.71},
        ],
    },
    {
        "page": 25,
        "chart_name": 'Factors Influencing Bank Switching',
        "unit": 'percentage',
        "extraction_method": 'manual_visual',
        "records": [
            {'category': 'Poor Customer Service', 'year': 2024, 'value': 47.31},
            {'category': 'High Fees', 'year': 2024, 'value': 45.98},
            {'category': 'Limited Access', 'year': 2024, 'value': 32.75},
            {'category': 'Inconvenient Mobile Services', 'year': 2024, 'value': 42.49},
            {'category': 'Lack of Transparency', 'year': 2024, 'value': 31.88},
            {'category': 'Better Products from Other Banks', 'year': 2024, 'value': 30.11},
            {'category': 'Long Waiting Times', 'year': 2024, 'value': 29.03},
            {'category': 'Security Concerns', 'year': 2024, 'value': 32.67},
            {'category': 'Poor Issue Resolution', 'year': 2024, 'value': 31.5},
            {'category': 'PWD Accessibility Issues', 'year': 2024, 'value': 10.11},
            {'category': 'Others', 'year': 2024, 'value': 10.94},
        ],
    },
    {
        "page": 27,
        "chart_name": 'Respondents Requiring Special Accommodation',
        "unit": 'percentage',
        "extraction_method": 'manual_visual',
        "records": [
            {'category': 'Requires Accommodation', 'year': 2024, 'value': 10.6},
            {'category': 'Requires Accommodation', 'year': 2023, 'value': 12.3},
            {'category': 'Does Not Require Accommodation', 'year': 2024, 'value': 89.45},
            {'category': 'Does Not Require Accommodation', 'year': 2023, 'value': 87.8},
        ],
    },
    {
        "page": 27,
        "chart_name": 'Independent Digital Banking Use Among Respondents Requiring Accommodation',
        "unit": 'percentage',
        "extraction_method": 'manual_visual',
        "records": [
            {'category': 'Can Use Independently', 'year': 2024, 'value': 93.0},
            {'category': 'Can Use Independently', 'year': 2023, 'value': 93.5},
            {'category': 'Cannot Use Independently', 'year': 2024, 'value': 7.0},
            {'category': 'Cannot Use Independently', 'year': 2023, 'value': 6.5},
        ],
    },
    {
        "page": 27,
        "chart_name": 'Banking Services Requiring Better Accessibility',
        "unit": 'percentage',
        "extraction_method": 'manual_visual',
        "records": [
            {'category': 'Mobile Banking', 'year': 2024, 'value': 55.47},
            {'category': 'Internet Banking', 'year': 2024, 'value': 35.99},
            {'category': 'ATM Services', 'year': 2024, 'value': 31.23},
            {'category': 'Account Opening', 'year': 2024, 'value': 20.78},
            {'category': 'Loan Applications', 'year': 2024, 'value': 33.82},
            {'category': 'Payment Processing', 'year': 2024, 'value': 22.14},
            {'category': 'Customer Support', 'year': 2024, 'value': 21.93},
            {'category': 'Card Services', 'year': 2024, 'value': 19.76},
            {'category': 'Branch Services', 'year': 2024, 'value': 16.26},
            {'category': 'Others', 'year': 2024, 'value': 5.04},
        ],
    },
    {
        "page": 29,
        "chart_name": 'Complaint Resolution Within Two Days',
        "unit": 'percentage',
        "extraction_method": 'manual_visual',
        "records": [
            {'category': 'Always', 'year': 2024, 'value': 75.44},
            {'category': 'Always', 'year': 2023, 'value': 65.41, 'notes': 'Chart value differs from narrative value of 66.4%.'},
            {'category': 'Sometimes', 'year': 2024, 'value': 16.25},
            {'category': 'Sometimes', 'year': 2023, 'value': 25.58},
            {'category': 'Rarely', 'year': 2024, 'value': 5.47},
            {'category': 'Rarely', 'year': 2023, 'value': 4.93},
            {'category': 'Never', 'year': 2024, 'value': 2.84},
            {'category': 'Never', 'year': 2023, 'value': 3.07},
        ],
    },
    {
        "page": 30,
        "chart_name": 'Net Promoter Score',
        "unit": 'percentage_points',
        "extraction_method": 'manual_visual',
        "records": [
            {'category': 'Promoters', 'year': 2024, 'value': 58.1},
            {'category': 'Promoters', 'year': 2023, 'value': 54.8},
            {'category': 'Passives', 'year': 2024, 'value': 27.7},
            {'category': 'Passives', 'year': 2023, 'value': 28.1},
            {'category': 'Detractors', 'year': 2024, 'value': 14.2},
            {'category': 'Detractors', 'year': 2023, 'value': 17.1},
            {'category': 'Net Promoter Score', 'year': 2024, 'value': 44.0, 'notes': 'Reported NPS retained; rounded promoters minus detractors gives 43.9.'},
            {'category': 'Net Promoter Score', 'year': 2023, 'value': 37.7},
        ],
    },
]

NARRATIVE_PAGES = [
    {
        "page": 8,
        "records": [
            {'metric': 'Respondents Aged 26-45', 'value': 62.01, 'unit': 'percentage', 'source_text': '62.01% of respondents were aged between 26-45.'},
            {'metric': 'Respondents Aged 26-35', 'value': 35.0, 'unit': 'percentage', 'source_text': '35% of respondents were in the 26-35 age range.'},
            {'metric': 'Respondents Aged 36-45', 'value': 27.0, 'unit': 'percentage', 'source_text': '27% of respondents were in the 36-45 age range.'},
            {'metric': 'Female Participation', 'value': 36.55, 'unit': 'percentage', 'source_text': 'Female participation accounted for 36.55%.'},
            {'metric': 'Respondents Using 2-3 Banks', 'value': 49.5, 'unit': 'percentage', 'source_text': '49.5% of respondents hold accounts with two to three banks.'},
            {'metric': 'Respondents Using One Bank', 'value': 36.7, 'unit': 'percentage', 'source_text': '36.7% of respondents remain loyal to a single bank.'},
        ],
    },
    {
        "page": 11,
        "records": [
            {'metric': 'Survey Responses', 'year': 2022, 'value': 33801, 'unit': 'respondents', 'source_text': 'The 2024 survey recorded 37,471 responses, compared to 33,608 in 2023 and 33,801 in 2022.'},
            {'metric': 'Survey Responses', 'year': 2023, 'value': 33608, 'unit': 'respondents', 'source_text': 'The 2024 survey recorded 37,471 responses, compared to 33,608 in 2023 and 33,801 in 2022.'},
            {'metric': 'Survey Responses', 'year': 2024, 'value': 37471, 'unit': 'respondents', 'source_text': 'The 2024 survey recorded 37,471 responses, compared to 33,608 in 2023 and 33,801 in 2022.'},
            {'metric': 'Respondents Unable to Use Banking Services Independently', 'year': 2023, 'value': 12.25, 'unit': 'percentage', 'source_text': '12.25% of respondents were unable to use banking services independently without assistance.'},
            {'metric': 'Respondents Unable to Use Banking Services Independently', 'year': 2024, 'value': 7.0, 'unit': 'percentage', 'source_text': '7.0% of respondents were unable to use banking services independently without assistance.'},
        ],
    },
    {
        "page": 19,
        "records": [
            {'metric': 'Overall Customer Satisfaction', 'category': 'Excellent', 'value': 51.82, 'unit': 'percentage', 'source_text': '51.82% of respondents rated their overall experience as Excellent.'},
            {'metric': 'Overall Customer Satisfaction', 'category': 'Very Good', 'value': 28.79, 'unit': 'percentage', 'source_text': '28.79% of respondents rated their overall experience as Very Good.'},
            {'metric': 'Overall Customer Satisfaction', 'category': 'Good', 'value': 12.65, 'unit': 'percentage', 'source_text': '12.65% of respondents rated their experience as Good.'},
            {'metric': 'Overall Customer Satisfaction', 'category': 'Average or Very Poor', 'value': 6.75, 'unit': 'percentage', 'source_text': '6.75% of respondents rated their experience as Average or Very Poor.'},
            {'metric': 'Positive Banking Experience', 'year': 2023, 'value': 96.9, 'unit': 'percentage', 'source_text': '96.9% of respondents rated their banking experience above three on a five-point scale.'},
            {'metric': 'Highest Satisfaction Rating', 'year': 2023, 'value': 49.7, 'unit': 'percentage', 'source_text': '49.7% of respondents awarded the highest score of five.'},
            {'metric': 'Four Out of Five Satisfaction Rating', 'year': 2023, 'value': 37.2, 'unit': 'percentage', 'source_text': '37.2% of respondents gave a satisfaction rating of four.'},
            {'metric': 'Neutral Satisfaction Rating', 'year': 2023, 'value': 10.0, 'unit': 'percentage', 'source_text': '10% of respondents provided a neutral score of three.'},
        ],
    },
    {
        "page": 20,
        "records": [
            {'metric': 'Importance of Banking Features', 'category': 'Mobile App', 'value': 42.86, 'unit': 'percentage', 'source_text': '42.86% of respondents prioritize mobile app functionality.'},
            {'metric': 'Importance of Banking Features', 'category': 'Customer Service', 'value': 14.29, 'unit': 'percentage', 'source_text': '14.29% emphasize the importance of good customer service.'},
            {'metric': 'Importance of Banking Features', 'category': 'Internet Banking', 'value': 14.29, 'unit': 'percentage', 'source_text': '14.29% of respondents value internet banking.'},
            {'metric': 'Importance of Banking Features', 'category': 'Access to Money', 'value': 14.29, 'unit': 'percentage', 'source_text': '14.29% consider easy access to their funds a top priority.'},
            {'metric': 'Importance of Banking Features', 'category': 'Account Opening', 'value': 14.29, 'unit': 'percentage', 'source_text': '14.29% emphasize the importance of an easy account opening process.'},
        ],
    },
    {
        "page": 24,
        "records": [
            {'metric': 'Factors Influencing Bank Switching', 'category': 'Poor Customer Service', 'value': 47.3, 'unit': 'percentage', 'source_text': 'Poor customer service was cited by 47.3% of respondents.', 'notes': 'Chart value on page 25 is 47.31%.'},
            {'metric': 'Factors Influencing Bank Switching', 'category': 'High Fees and Charges', 'value': 46.0, 'unit': 'percentage', 'source_text': '46.0% cited high fees and charges as a reason for switching banks.', 'notes': 'Chart value on page 25 is 45.98%.'},
            {'metric': 'Factors Influencing Bank Switching', 'category': 'Limited Access', 'value': 42.5, 'unit': 'percentage', 'source_text': '42.5% cited limited access to banking services.', 'notes': 'Chart value on page 25 is 32.75%.'},
            {'metric': 'Factors Influencing Bank Switching', 'category': 'Inconvenient Digital or Mobile Banking', 'value': 32.8, 'unit': 'percentage', 'source_text': '32.8% cited inconvenient digital or mobile banking.', 'notes': 'Chart value on page 25 is 42.49%.'},
            {'metric': 'Factors Influencing Bank Switching', 'category': 'Lack of Transparency', 'value': 31.9, 'unit': 'percentage', 'source_text': '31.9% cited lack of transparency.'},
            {'metric': 'Factors Influencing Bank Switching', 'category': 'Long Wait Times', 'value': 30.1, 'unit': 'percentage', 'source_text': '30.1% cited long wait times.'},
            {'metric': 'Factors Influencing Bank Switching', 'category': 'Security Concerns', 'value': 29.0, 'unit': 'percentage', 'source_text': '29.0% cited security concerns.', 'notes': 'Chart value on page 25 is 32.67%.'},
            {'metric': 'Factors Influencing Bank Switching', 'category': 'Poor Issue Resolution', 'value': 32.7, 'unit': 'percentage', 'source_text': '32.7% cited poor issue resolution.', 'notes': 'Chart value on page 25 is 31.50%.'},
            {'metric': 'Factors Influencing Bank Switching', 'category': 'Disability Accessibility', 'value': 10.1, 'unit': 'percentage', 'source_text': '10.1% cited lack of accessibility for persons with disabilities.'},
            {'metric': 'Factors Influencing Bank Switching', 'category': 'Better Offers at Competing Banks', 'value': 10.9, 'unit': 'percentage', 'source_text': '10.9% cited better offers at competing banks.'},
        ],
    },
    {
        "page": 26,
        "records": [
            {'metric': 'Special Accommodation Requirements', 'value': 10.63, 'unit': 'percentage', 'source_text': '10.63% of respondents require special accommodations such as braille, ramps or screen readers.'},
            {'metric': 'Independent Digital Banking Use Among Respondents Requiring Accommodation', 'value': 93.04, 'unit': 'percentage', 'source_text': '93.04% of respondents requiring special accommodation can independently use digital banking services.'},
            {'metric': 'Accessibility Requirements', 'category': 'Mobile Banking', 'value': 55.47, 'unit': 'percentage', 'source_text': '55.47% identified mobile banking as requiring better accessibility.'},
            {'metric': 'Accessibility Requirements', 'category': 'Internet Banking', 'value': 35.99, 'unit': 'percentage', 'source_text': '35.99% identified internet or online banking as requiring better accessibility.'},
            {'metric': 'Accessibility Requirements', 'category': 'ATM Services', 'value': 31.23, 'unit': 'percentage', 'source_text': '31.23% identified ATM services as requiring better accessibility.'},
            {'metric': 'Accessibility Requirements', 'category': 'Payment Processing', 'value': 33.82, 'unit': 'percentage', 'source_text': '33.82% identified payment processing as requiring better accessibility.'},
        ],
    },
    {
        "page": 29,
        "records": [
            {'metric': 'Complaints Always Resolved Within Two Days', 'year': 2024, 'value': 75.44, 'unit': 'percentage', 'source_text': '75.44% of respondents reported that their bank always resolves complaints within two days.'},
            {'metric': 'Complaints Always Resolved Within Two Days', 'year': 2023, 'value': 66.4, 'unit': 'percentage', 'source_text': 'The report states 66.4% for 2023.', 'notes': 'Chart value is 65.41%.'},
            {'metric': 'Complaints Always Resolved Within Two Days', 'year': 2022, 'value': 68.9, 'unit': 'percentage', 'source_text': 'The report states 68.9% for 2022.'},
            {'metric': 'Complaints Sometimes Resolved Within Two Days', 'year': 2024, 'value': 16.25, 'unit': 'percentage', 'source_text': '16.25% of customers indicated that complaints are sometimes resolved within two days.'},
            {'metric': 'Complaints Sometimes Resolved Within Two Days', 'year': 2023, 'value': 25.6, 'unit': 'percentage', 'source_text': 'The narrative reports 25.6% for 2023.', 'notes': 'Chart value is 25.58%.'},
        ],
    },
    {
        "page": 30,
        "records": [
            {'metric': 'Customer Loyalty', 'category': 'Promoters', 'year': 2023, 'value': 54.8, 'unit': 'percentage', 'source_text': 'Promoters increased from 54.8% in 2023.'},
            {'metric': 'Customer Loyalty', 'category': 'Promoters', 'year': 2024, 'value': 58.1, 'unit': 'percentage', 'source_text': 'Promoters increased to 58.1% in 2024.'},
            {'metric': 'Customer Loyalty', 'category': 'Passives', 'year': 2023, 'value': 28.1, 'unit': 'percentage', 'source_text': 'Passives decreased from 28.1% in 2023.'},
            {'metric': 'Customer Loyalty', 'category': 'Passives', 'year': 2024, 'value': 27.7, 'unit': 'percentage', 'source_text': 'Passives decreased to 27.7% in 2024.'},
            {'metric': 'Customer Loyalty', 'category': 'Detractors', 'year': 2023, 'value': 17.1, 'unit': 'percentage', 'source_text': 'Detractors decreased from 17.1% in 2023.'},
            {'metric': 'Customer Loyalty', 'category': 'Detractors', 'year': 2024, 'value': 14.2, 'unit': 'percentage', 'source_text': 'Detractors decreased to 14.2% in 2024.'},
            {'metric': 'Net Promoter Score', 'year': 2023, 'value': 37.7, 'unit': 'NPS points', 'source_text': 'The Net Promoter Score was 37.7 in 2023.'},
            {'metric': 'Net Promoter Score', 'year': 2024, 'value': 44.0, 'unit': 'NPS points', 'source_text': 'The Net Promoter Score rose to 44.0 in 2024.'},
        ],
    },
]

GEOGRAPHY_PAGES = [
    {
        "page": 12,
        "records": [
            {'county': 'Nairobi', 'value': 36.88, 'unit': 'percentage', 'source_text': 'Nairobi City accounts for 36.88% of respondents.'},
            {'county': 'Meru', 'value': 11.16, 'unit': 'percentage', 'source_text': 'Meru accounts for 11.16% of responses.'},
            {'county': 'Uasin Gishu', 'value': 10.44, 'unit': 'percentage', 'source_text': 'Uasin Gishu accounts for 10.44% of responses.'},
            {'county': 'Mombasa', 'value': 5.37, 'unit': 'percentage', 'source_text': 'Mombasa accounts for 5.37% of respondents.'},
            {'county': 'Kiambu', 'value': 4.73, 'unit': 'percentage', 'source_text': 'Kiambu accounts for 4.73% of respondents.'},
            {'county': 'Nakuru', 'value': 3.37, 'unit': 'percentage', 'source_text': 'Nakuru accounts for 3.37% of respondents.'},
            {'county': 'Kisumu', 'value': 2.71, 'unit': 'percentage', 'source_text': 'Kisumu accounts for 2.71% of respondents.'},
            {'county': 'Samburu', 'value': 0.11, 'unit': 'percentage', 'source_text': 'Samburu accounts for 0.11% of responses.'},
            {'county': 'Marsabit', 'value': 0.19, 'unit': 'percentage', 'source_text': 'Marsabit accounts for 0.19% of responses.'},
            {'county': 'Tana River', 'value': 0.2, 'unit': 'percentage', 'source_text': 'Tana River accounts for 0.20% of responses.'},
        ],
    },
]

RANKING_PAGES = [
    {
        "page": 18,
        "records": [
            {'ranking_category': 'Overall Customer Experience', 'rank': 1, 'bank_name': 'KCB Bank (K)', 'source_text': 'Best Overall: KCB Bank (K).'},
            {'ranking_category': 'Overall Customer Experience', 'rank': 2, 'bank_name': 'NCBA Bank (K) Plc', 'source_text': 'Second Best Overall: NCBA Bank (K) Plc.'},
            {'ranking_category': 'Overall Customer Experience', 'rank': 3, 'bank_name': 'Equity Bank (K)', 'source_text': 'Third Best Overall: Equity Bank (K).'},
        ],
    },
    {
        "page": 18,
        "records": [
            {'ranking_category': 'Tier Customer Experience', 'tier': 'Tier 1', 'rank': 1, 'bank_name': 'KCB Bank (K)', 'source_text': 'Best Tier 1: KCB Bank (K).'},
            {'ranking_category': 'Tier Customer Experience', 'tier': 'Tier 1', 'rank': 2, 'bank_name': 'NCBA Bank (K) Plc', 'source_text': 'Second Best Tier 1: NCBA Bank (K) Plc.'},
            {'ranking_category': 'Tier Customer Experience', 'tier': 'Tier 1', 'rank': 3, 'bank_name': 'Equity Bank (K)', 'source_text': 'Third Best Tier 1: Equity Bank (K).'},
        ],
    },
    {
        "page": 18,
        "records": [
            {'ranking_category': 'Tier Customer Experience', 'tier': 'Tier 2', 'rank': 1, 'bank_name': 'Family Bank', 'source_text': 'Best Tier 2: Family Bank.'},
            {'ranking_category': 'Tier Customer Experience', 'tier': 'Tier 2', 'rank': 2, 'bank_name': 'National Bank of Kenya', 'source_text': 'Second Best Tier 2: National Bank of Kenya.'},
            {'ranking_category': 'Tier Customer Experience', 'tier': 'Tier 2', 'rank': 3, 'bank_name': 'Prime Bank', 'source_text': 'Third Best Tier 2: Prime Bank.'},
        ],
    },
    {
        "page": 18,
        "records": [
            {'ranking_category': 'Most Improved Customer Experience', 'tier': 'Not Applicable', 'rank': 1, 'bank_name': 'Absa Bank (K) Plc', 'source_text': 'Most improved overall: Absa Bank (K) Plc.'},
        ],
    },
]
