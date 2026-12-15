# Lab 5 – Results

Project: *Global burden of endometriosis, economic development and health spending, 1990–2023.*

## Task 5.1 – Plan of the analyses

### What the database holds (checked in PostgreSQL)

| Code | Indicator | Sex stored | Countries | Years |
|---|---|---|---|---|
| ENDO_PREV_ASR | Endometriosis – prevalence, age-standardized rate | FMLE | 200 | 1990–2023 |
| ENDO_INC_ASR, ENDO_YLD_ASR (and the NUM / RATE versions) | Incidence, YLDs | FMLE | 200 | 1990–2023 |
| NY.GDP.PCAP.CD | GDP per capita (current US$) | BTSX | 214 | 1990–2023 |
| SH.XPD.CHEX.GD.ZS | Current health expenditure (% of GDP) | BTSX | 193 | 2000–2023 |
| SH.XPD.CHEX.PC.CD | Current health expenditure per capita (US$) | BTSX | 193 | 2000–2023 |
| SP.DYN.TFRT.IN | Fertility rate (births per woman) | BTSX | 217 | 1990–2023 |

Two consequences for all the analyses:

- The endometriosis indicators are stored for females only (the disease exists only in females) and the World Bank
  indicators for both sexes. Every analysis therefore averages **one sex per indicator**, as in lab 4: never a
  mix of sexes in one mean.
- Health expenditure starts in 2000, so the earliest period usable with it is 2000–2004.

The unit of analysis is always **one country**: each indicator is first averaged per country over a range of years,
so that a country counts once and a missing year does not matter much. Only countries (not regional or world
aggregates) are used.

---

### Analysis 1 – Relationship between health spending and endometriosis, with a control (statistical)

- **Question:** Do countries that spend more on health have a different prevalence of endometriosis, and is it
  really the spending, or the wealth of the country?
- **Indicators:** y = ENDO_PREV_ASR (age-standardized prevalence); x = SH.XPD.CHEX.GD.ZS (health expenditure,
  % of GDP); control = NY.GDP.PCAP.CD (GDP per capita), always as log10.
- **Unit and years:** one row per country, mean over 2015–2019 (the five years before COVID-19). About 190
  countries have all three values.
- **Method:** Pearson r and Spearman ρ (SciPy); simple regression `y ~ x` and controlled regression
  `y ~ x + log10(GDP)` (statsmodels), with the slope of x, its 95% confidence interval and p-value.
- **What a result would mean:** a clear simple slope that shrinks towards 0 with the control would show that
  the relation is mostly due to wealth (confounding). A slope whose interval still excludes 0 would mean that,
  among countries with the same GDP, spending still goes with a different prevalence.
  The age-standardized prevalence is a modelled estimate, and a better health system also detects more cases,
  so a positive slope does not mean that spending causes the disease.

### Analysis 2 – Which countries' endometriosis prevalence rose, from their starting situation? (machine learning)

- **Question:** From what a country looked like in 2000–2004, can we tell whether its age-standardized
  endometriosis prevalence will have risen by at least a given percentage by 2019–2023?
- **Case:** one country (about 190 rows), so the same country is never in the training and the test data.
- **Target y:** 1 if the relative change of ENDO_PREV_ASR between the mean of 2000–2004 and the mean of
  2019–2023 is at least a threshold, else 0. The threshold is a setting; its default is chosen after looking at
  the real distribution of the changes, so that the two classes are about balanced (the changes of
  modelled rates may be small, so this is checked before the page is built).
- **Features X** (all averaged over 2000–2004, the start only):
  health expenditure (% of GDP), log10 of GDP per capita, fertility rate, and the endometriosis prevalence of
  the start period itself.
- **Why no information from the future leaks:** every feature is measured in 2000–2004, before the period used
  for the target (2019–2023). The target is built only from the two period means. Missing feature values are
  filled by an imputer inside the pipeline, fitted on the training countries only, never before the split.
  Countries without a value for the target are dropped.
- **Baseline:** `DummyClassifier(strategy="most_frequent")`. A model is useful only if it clearly beats its
  accuracy and finds some of the countries of the positive class (sensitivity above 0).
- **Algorithms:** k-nearest neighbours (k, weights, metric) and support vector machine (C, kernel, gamma), both
  described once with their parameters, so that the page builds its inputs from the descriptions.
- **Validation:** hold-out (stratified) and leave-one-out; confusion matrix with sensitivity, specificity,
  precision, NPV and accuracy.
- **What a result would mean:** if KNN and SVM do not beat the baseline, the starting situation does not tell
  which countries changed; that is also a result. Limits: the rates are modelled estimates (the model that
  produced them may itself use covariates such as income), few countries, and missing years.

### Optional third analysis – Are the regions different? (statistical)

Mean of ENDO_PREV_ASR per country, 2015–2019, compared between World Bank regions with Kruskal–Wallis H
(Mann–Whitney U for two regions), with the mean and the median per region. Done only if time allows.

---

## Task 5.5 – Results and interpretation

(To be filled in after the analyses run on the real data.)
