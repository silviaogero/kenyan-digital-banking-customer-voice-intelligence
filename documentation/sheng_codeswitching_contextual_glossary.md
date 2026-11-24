# Contextual Glossary of Sheng, Kiswahili, Code-Switched and Informal Banking Expressions

**Project:** Kenyan Digital Banking Customer Voice Intelligence (Group 2)  
**CRISP-DM Phase:** Section 3.2 (Data Preparation) and Section 5.4 (Kenyan Language-Aware NLP)  
**Dataset:** 1,200 Annotated Reviews (Equity Mobile, KCB Mobile, MCo-opCash Retail)  


---

## 1. Empirical Prevalence Summary

This contextual glossary documents recurring Kiswahili, Sheng, code-switched, regional East African, Kenyan fintech, and informal SMS/phonetic expressions identified across the 1,200 manually annotated Google Play Store reviews (400 each for Equity Mobile, KCB Mobile, and MCo-opCash Retail).

Out of 1,721 unique tokens, 132 reviews (11.00%) contain non-standard or localized linguistic features.

| Language / Linguistic Style Category | Count | Share (%) | Key Observations Across Banking Apps |
|---|---:|---:|---|
| Standard English | 1,058 | 88.17% | Baseline standard English reviews across all three banking applications. |
| Informal English (SMS Slang and Phonetic Typos) | 75 | 6.25% | Unapostrophized negations (dont, doesnt, aint), SMS shorthand (coz, u, acc, hrs), and typos (convinient, transcation). |
| English with Kenyan Fintech Terms | 28 | 2.33% | Local payment rails and banking products: mpesa (11), ussd (9), till/tills (9), safaricom (5), paybill (3), vooma, hekima, simba. |
| Code-Switched (English + Swahili/Sheng) | 15 | 1.25% | Mixed-language feedback (e.g., "Hii app inabore...", "bure kabisa", "haina madelays"). |
| Kiswahili / Sheng (Predominant) | 9 | 0.75% | Reviews predominantly written in Kiswahili or Sheng. Combined with the 15 code-switched reviews above, localized Swahili/Sheng feedback accounts for 24 reviews (2.00%). |
| Emoji-Only / Non-Alphabetic | 10 | 0.83% | Reviews composed solely of emojis or punctuation without alphabetic tokens. |
| Regional / Foreign (Kinyarwanda, Luganda, French) | 5 | 0.42% | Subsidiary users across East Africa (Equity Rwanda/Uganda customers writing in Kinyarwanda, Luganda, and French). |

**Localized Swahili/Sheng prevalence:** The combined total of 24 reviews (2.00%) comprises 15 English + Swahili/Sheng code-switched reviews (1.25%) and 9 predominantly Kiswahili/Sheng reviews (0.75%). The distribution across applications is reported as MCo-opCash (2.75%), KCB Mobile (1.75%), and Equity Mobile (1.50%).

## 2. Contextual Glossary: Sheng, Kiswahili and Regional Expressions

The following 26 entries map localized expressions to their contextual banking meanings, sentiment polarity, supervised target category (`primary_category`), and TF-IDF normalized expansion.

| Expression | Language | Frequency | Contextual Meaning and Dataset Example | Polarity and Target Category | TF-IDF Expansion |
|---|---|---:|---|---|---|
| bure kabisa | Kiswahili | 3 | Completely useless / total waste of time. Example: "Useless, can't even register. Bure kabisa" (Row 938). | Strong Negative. `APP_PERFORMANCE` / `LOGIN_AUTHENTICATION` | `bure_kabisa completely useless` |
| inakataa | Kiswahili | 2 | Refuses to work / rejects user action. Example: "...nataka kutumia hii app inakataa" (Row 483). | Negative. `APP_PERFORMANCE` | `inakataa refuses not working` |
| nkt | Kenyan Slang | 2 | Clicking tongue in frustration or disgust. Example: "Very slow, unable to change password nkt" (Row 886). | Negative. `APP_PERFORMANCE` / `CUSTOMER_SUPPORT` | `nkt frustrated disgusted` |
| ngori kuruka | Sheng | 1 | Super dope / works exceptionally well (ngori flips positive with kuruka). Example: "app ni ngori kuruka..." (Row 24). | Strong Positive. `POSITIVE_EXPERIENCE` | `ngori_kuruka very good excellent` |
| haina madelays | Code-Switched Sheng | 1 | Has no delays / fast execution (Swahili haina + Sheng prefix ma- + delays). Example: "...Haina madelays" (Row 24). | Positive. `POSITIVE_EXPERIENCE` | `haina_madelays no delays fast` |
| inabore | Code-Switched Sheng | 1 | It is annoying / frustrating (Swahili prefix ina- + English bore). Example: "Hii app inabore..." (Row 1077). | Negative. `APP_PERFORMANCE` | `inabore frustrating annoying` |
| ndo upate... bana | Sheng | 1 | Just so you can get [service], man (emphasizing long queues). Example: "...wait like 3hrs ndo upate service bana" (Row 1077). | Negative. `APP_PERFORMANCE` / `CUSTOMER_SUPPORT` | `ndo_upate just to get` |
| haifunguki | Kiswahili | 1 | Fails to open / crashes on launch. Example: "...app yenyewe haifunguki" (Row 911). | Negative. `APP_PERFORMANCE` | `haifunguki fails to open crashing` |
| wasee wa coop | Sheng | 1 | Co-op