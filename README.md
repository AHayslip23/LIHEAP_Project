# LIHEAP_Project

Statistical analysis of how LIHEAP energy-assistance enrollment relates to CalFresh and food bank distribution across San Diego County zip codes (January 2023 – August 2025): lag effects, policy-period shifts, demographic segments, sensitivity testing and one-month-ahead forecasting.

A San Diego Data Science Alliance project. The final write-ups are [`reports/Correlation_StatisticalReport.pdf`](reports/Correlation_StatisticalReport.pdf) (correlations) and [`reports/PredictiveModel_EvaluationReport.pdf`](reports/PredictiveModel_EvaluationReport.pdf) (forecasting models).

**Live dashboard:** [https://liheapproject-vpwsxmw8wlptpcquxcczh9.streamlit.app/](https://liheapproject-vpwsxmw8wlptpcquxcczh9.streamlit.app/)

## Key findings

- LIHEAP enrollment tracks CalFresh dollars closely (Spearman ρ 0.66–0.69 across lags 0–3) and food bank pounds moderately (ρ 0.42–0.43), over February 2023 – August 2025.
- No time lag (0–3 months) is clearly best, and within zip codes the month-to-month link is near zero: LIHEAP marks *where* food assistance is needed more than *when*.
- Correlations held through every policy change from 2023 to 2025 and when any single month was dropped.
- Per household, correlations fall by 0.14–0.17 for CalFresh and 0.08–0.10 for food bank but stay moderate (ρ ≈ 0.51 and ≈ 0.34).
- The food bank link holds in high-poverty zip codes (ρ = 0.56) and disappears in low-poverty ones (ρ = −0.06); CalFresh correlations are similar in every demographic tier (ρ 0.50–0.68).
- For one-month-ahead forecasts (trained on 2023–2024, tested on January–August 2025), repeating last month's value beats every model on the same zip-months: 1.4% error for CalFresh vs 1.7% for the best model (linear regression), and 10.4% for food bank vs 10.8%. For food bank, cross-validation could not separate the models, and its pick (a random forest) was the least accurate on the test months. LIHEAP adds only a small signal beyond last month's value, mostly about *which* zip codes need more assistance.
- Policy indicators never improved forecast accuracy: adding them made test error worse by 0.4–1.5 points in five of six comparisons and left the sixth unchanged. For CalFresh, every model with policy indicators was less accurate in the April and July 2025 policy-change months. The 90% prediction intervals covered 94.7%–98.6% (CalFresh) and 94%–96% (food bank) of test values.

## Pipeline

Run the notebooks in `notebooks/` in this order, with `notebooks/` as the working directory (the default when you open a notebook in Jupyter or VS Code). Each reads and writes its datasets in `data/` (by subfolder) and saves charts to `figures/`.

| Step | Notebook | Main output |
|---|---|---|
| 1 | `Data Cleaning LIHEAP.ipynb` | `LIHEAP/LIHEAP_validated.csv` |
| 2 | `Calfresh Data Cleaning.ipynb` | `CalFresh/CalFresh_cleaned.csv` |
| 3 | `Food Banks Data Cleaning.ipynb` | `Food Bank/FoodBank_cleaned.csv` |
| 4 | `Coverage Matrix + Standardization of Data Sets.ipynb` | `Integrated/Assistance_Integrated.csv` |
| 5 | `Census_Demographic_Pull.ipynb` | `ACS/Demographics_SD_ZipCode.csv` |
| 6 | `Merge of Census and Integrated Datasets.ipynb` | `Integrated/Assistance_Demographics_Master.csv` |
| 7 | `Notebook for Policy Annotations.ipynb` | `Policy_TimeLag/Policy_Annotations.csv` |
| 8 | `TimeLag_Generation.ipynb` | `LIHEAP/LIHEAP_lags.csv` |
| 9 | `Merge LIHEAP and Policy Annotation.ipynb` | `Policy_TimeLag/TimeLag_PolicyAnnotated.csv` |
| 10 | `TimeLag_PreliminaryCorrelations.ipynb` | preliminary lag correlations |
| 11 | `Spatial_Analysis.ipynb` | `Spatial/Zip_Segments.csv`, spatial clusters, maps |
| 12 | `Segment Analysis by Demographics.ipynb` | segment correlations |
| 13 | `Correlation_Analysis.ipynb` | final correlations, `Modeling/Zip_Correlation_Ranking.csv`, report figures |
| 14 | `Predictive_Modeling_Revised.ipynb` | `Modeling/Predictive_Features.csv`, `Modeling/Feature_Dictionary.csv`, model comparison |
| 15 | `Model_Validation.ipynb` | cross-validation, held-out test and policy sensitivity results (writes no files) |

Output paths are relative to `data/`.

Steps 14 and 15 use the same split: train on February 2023 – December 2024, with 12 expanding-window cross-validation folds over 2024, and test on January – August 2025, the last months with CalFresh and food bank data. Step 15 reads `Modeling/Predictive_Features.csv` from step 14.

After step 14, the dashboard in `app/` can be started (see below). It trains its forecasting models from `data/Modeling/Predictive_Features.csv` the first time it runs.

## Running the dashboard

The interactive Streamlit dashboard lives in `app/`. Requires Python 3.12 (3.10+ should work).

1. Open a terminal in the repository root:
   ```
   cd LIHEAP_Project
   ```
2. Install the packages (first time only):
   ```
   pip install -r app/requirements.txt
   ```
3. Start the app:
   ```
   python -m streamlit run app/Home.py
   ```
4. Your browser opens at http://localhost:8501. If it doesn't, paste that address in. Pages are listed in the left sidebar.
5. Stop the app with **Ctrl + C** in the terminal.

The first time you open **Scenario Analysis**, the app trains the CalFresh and food bank models (about a minute) and saves them to `app/models/scenario_models.joblib`; later runs load that file instantly. To retrain by hand, for example after `Predictive_Features.csv` changes, run `python app/train_models.py` or delete the `.joblib` file.

While the app is running, saved code changes appear after clicking **Rerun** in the browser (or pressing **R**).

**Troubleshooting**
- `'streamlit' is not recognized`: Streamlit is not installed in this Python; run step 2 or use `python -m streamlit run app/Home.py`.
- `ModuleNotFoundError: No module named 'scenario'`: start the app from `app/Home.py`, not from a file in `app/pages/`.
- `FileNotFoundError` for a CSV: run the command from the repository root and check that `data/Modeling/Predictive_Features.csv` exists.
- **Deploy** button says "The app's code is not connected to a remote GitHub repository": the running app is a copy outside this repository. Stop every running Streamlit (Ctrl + C), `cd` into `LIHEAP_Project`, start the app again and check that the browser is on the new `localhost:8501` tab. In VS Code, use **File > Open Folder** on `LIHEAP_Project` so terminals start in the repository. You can also skip the button and deploy from share.streamlit.io (below).

**Deploying to Streamlit Community Cloud:** the dashboard is live at https://liheapproject-vpwsxmw8wlptpcquxcczh9.streamlit.app/. To deploy it again, at share.streamlit.io choose **Create app**, select this repository and branch `main`, set the main file path to `app/Home.py` (with a forward slash, even on Windows), and set Python 3.12 under Advanced settings (it defaults to a newer version). Packages come from `app/requirements.txt`, which requires Streamlit 1.50 or later; the first visit after each deploy trains the models. Every push to `main` redeploys the live app automatically.

## Repository layout

- `notebooks/`: the 15 pipeline notebooks (run with `notebooks/` as the working directory)
- `app/`: the Streamlit dashboard
  - `Home.py`: entry page (`streamlit run app/Home.py`)
  - `pages/`: one file per dashboard component: `1_Map.py`, `2_Time_Series.py`, `3_Policy_Timeline.py`, `4_Correlation_Explorer.py`, `5_Forecast.py`, `6_Scenario_Analysis.py`, `7_Demographics.py`, `8_Policy_Impact.py`
  - `assets/`: San Diego Data Science Alliance logo files shown in the sidebar
  - `utils.py`: shared data loading, sidebar filters (program, time period, policy regime, city, zip code) and shared helpers
  - `models/`: trained models, created on first run (`scenario_models.joblib`)
  - `train_models.py`: fits the CalFresh and food bank models from `data/Modeling/Predictive_Features.csv` and saves them to `app/models/scenario_models.joblib`
  - `scenario.py`: scenario engine that loads those models to predict CalFresh dollars and food bank pounds under a changed LIHEAP enrollment
  - `requirements.txt`: packages for Streamlit Community Cloud
- `.streamlit/config.toml`: dashboard theme (Data Science Alliance colors and font); a copy in `app/.streamlit/` applies when running from `app/`
- `.devcontainer/devcontainer.json`: GitHub Codespaces / VS Code dev container that installs `app/requirements.txt`, opens `README.md` and `app/Home.py` and starts the dashboard on port 8501
- `documentation/`: `LIHEAP_Dashboard_TechnicalDocumentation.docx` (code location, architecture, data pipeline, dependencies, deployment, testing, known issues) and `LIHEAP_Dashboard_UserGuide.docx`
- `docs/images/`: dashboard screenshots and the architecture diagram used in the user guide and technical documentation
- `test_dashboard.py`: automated check that every dashboard page loads and responds to its filters (`python test_dashboard.py`)
- `data/`: the CSV, Excel and GeoJSON datasets the notebooks read and write, grouped by source and stage:
  - `LIHEAP/`, `CalFresh/`, `Food Bank/`: raw and cleaned program data
  - `ACS/`: census demographics by zip code
  - `Integrated/`: coverage matrices and the merged assistance datasets
  - `Policy_TimeLag/`: policy annotations and the lag-annotated LIHEAP data
  - `Spatial/`: zip-code boundaries, spatial clusters and zip segments
  - `Modeling/`: predictive features, feature dictionary and zip correlation ranking
- `figures/`: charts from the analysis notebooks; `figures/maps/` holds the spatial maps
- `reports/`: project deliverables as PDFs
  - `Correlation_StatisticalReport.pdf`: final correlation analysis (lags, policy, demographics, sensitivity)
  - `LIHEAP_DataDictionary.pdf`, `LIHEAP_DataQualityReport.pdf`: LIHEAP data documentation
  - `DataIntegration_QualityAssessment.pdf`: integration of LIHEAP, CalFresh and food bank data
  - `Demographic_Summary_Report.pdf`: census demographics by zip code
  - `Policy_Changes_Inventory.pdf`, `Policy_Impact_Assessment.pdf`, `Policy_Timeline_Visualization.pdf`, `External_Factors_Log.pdf`: policy context
  - `TimeLag_Methodology.pdf`: time-lag approach
  - `Geographic_Disparity_Report.pdf`, `Spatial_Maps_Export.pdf`: spatial analysis and maps
  - `PredictiveModel_EvaluationReport.pdf`: forecasting models (features, model comparison, cross-validation, held-out test, policy and geographic validation)
  - `LIHEAP and Food Assistance Findings (2023–2025).pdf`: findings presentation (14 slides: method, findings, conclusions, next steps and a two-slide appendix of detailed test results)

## Setup

`Census_Demographic_Pull.ipynb` needs a free Census API key (https://api.census.gov/data/key_signup.html). Put it in a `.env` file in the repository root:

```
CENSUS_API_KEY=your_key_here
```

`load_dotenv()` finds it from `notebooks/` by searching parent folders. `.env` is git-ignored and must never be committed.

## Data notes

- Record-level LIHEAP pledge data is not included: the 36 monthly Power BI exports (`data/LIHEAP/LIHEAP - <MONTH> <YEAR>.csv`, January 2023 to December 2025) that step 1 reads, plus `LIHEAP_2023_2025.csv`, `LIHEAP_standardized.csv` and `missing_or_invalid_zip.csv`. All are git-ignored. To rerun step 1, download the exports from the "LIHEAP Raw" Google Drive folder, save each sheet as a CSV with the same name in `data/LIHEAP/`, and run the notebook. Its validated zip-level output, `data/LIHEAP/LIHEAP_validated.csv`, is included.
- `data/Spatial/Assistance_Spatial.geojson` (about 550 MB) exceeds GitHub's file-size limit and is regenerated by `Spatial_Analysis.ipynb`.
- Zip-level LIHEAP data covers January 2023 to December 2025 (98.4% of records map to a San Diego County zip code since Commit #27). CalFresh and food bank data end in August 2025, so analyses that need all three programs use January 2023 to August 2025.

## Changelog

**Commit #67: Dev container installs the dashboard requirements**
- `.devcontainer/devcontainer.json` now installs from `app/requirements.txt` instead of a `requirements.txt` at the repository root, which does not exist. A new Codespace or VS Code dev container gets pandas, plotly, scikit-learn and joblib, so the dashboard starts without a manual `pip install` (rebuild an existing container to pick this up).
- Removed the README's Known issues section; all of its items are now resolved.
- `documentation/LIHEAP_Dashboard_TechnicalDocumentation.docx` (and its Google Doc): the dev container note now says it installs `app/requirements.txt`, and the "Dev container installs only streamlit" known issue is removed.
- Changelog entries for Commits #65 and #66.

**Commit #66: Findings deck PDF updated** (`37952d5`)
- `reports/LIHEAP and Food Assistance Findings (2023–2025).pdf` re-exported from the Google Slides deck (14 slides) with the changes below.
- Slide 9: the title now reads "Food bank pounds track LIHEAP in high-poverty zips, but the gap isn't conclusive", and a new "Not conclusive" bullet explains why. With each zip code counted once (26–28 per group), the poverty gap (ρ = 0.56 vs −0.06) has p = 0.019, short of the p < 0.0042 threshold for 12 tests. Bullet text is 14 pt so all four bullets fit.
- Slide 10: the larger map from Commit #65, with the hot spots listed by map number (1 La Mesa to 10 San Diego 92115) and the cold spots by map letter (A, C).
- Speaker notes on slides 3–12 rewritten to match the slides; they had kept figures from earlier versions (for example 7 hot spots, 19 policies and 11.4% food bank forecast error). The PDF export does not include speaker notes.

**Commit #65: Larger map for the findings deck** (`a1b714e`)
- `figures/maps/Map9_Combined_Clusters_Slide.png` rebuilt from `Map9_Combined_Clusters.png`: the county map with its legend and urban detail inset beside it. The numbered hot-spot, cold-spot and no-data lists were dropped from the image, so the map is about 1.6 times larger on slide 10.

**Commit #64: Dashboard documentation rewritten and model findings aligned** (`d507f25`)
- Rewrote the dashboard user guide and technical documentation for the 2023–2025 dashboard (Google Docs in the Deliverables folder; `.docx` copies in `documentation/`): data coverage, the **2023–25** button, the two Huber linear regression models and their accuracy, the policy-indicator finding, pipeline step 15, 42 tests, new known issues (CalFresh and food bank data end in August 2025; the food bank model was chosen on the test months) and the changes through Commit #63. Both use the new screenshots and architecture diagram.
- `reports/PredictiveModel_EvaluationReport.pdf`: the policy-indicator finding now matches the notebooks (never improved accuracy; worse by 0.4–1.5 points in five of six comparisons), interval coverage is given for all 12 models, and Linear Regression is the recommended cross-check for both targets.
- Key findings above matched to `Predictive_Modeling_Revised.ipynb` and `Model_Validation.ipynb`.

**Commit #63: Dashboard findings match the final modeling notebooks** (`727b791`)
- Home key findings and the Forecast "How good is it?" box: adding policy indicators never improved accuracy, and for CalFresh it hurt in the April and July 2025 policy-change months; LIHEAP enrollment adds only a small signal. All 42 checks in `test_dashboard.py` pass.
- New screenshots in `docs/images/` (sidebar and filters, Forecast, Scenario Analysis, Policy Impact) and a redrawn architecture diagram.
- `Predictive_Modeling_Revised.ipynb`: the food bank random forest's test-month bias range corrected to −0.04 to +0.07.

**Commit #61: Modeling notebook conclusions rewritten** (`975130a`)
- `Predictive_Modeling_Revised.ipynb` and `Model_Validation.ipynb`: conclusions, policy-indicator answer and recommendations rewritten for the final results (markdown only).

**Commits #42 and #58: Dashboard updated for the 2023–2025 data** (`ee2b407`, `fd1c723`)
- `app/utils.py`: LIHEAP is no longer limited to January–July 2023; the panel uses zip-level LIHEAP for January 2023 – December 2025. The time period slider now runs to December 2025, and the **2023** quick-pick is replaced by **2023–25** (January 2023 – August 2025, the months with data for all three programs). Coverage captions on Map, Time Series, Policy Timeline and Policy Impact use one shared note.
- `app/train_models.py`: both deployed models are now Huber linear regressions without policy indicators (CalFresh alpha 1.0, food bank alpha 0.01), the best models on the held-out January–August 2025 months in `Model_Validation.ipynb`. They are refit on February 2023 – August 2025, and the 90% intervals use expanding-window folds starting from 11 training months (CalFresh ×0.96–×1.05, food bank ×0.73–×1.37).
- Home: LIHEAP month count and range computed from the data (36 months), model disclaimer, key findings and data sources rewritten for the 2023–2025 results; removed the outdated mention of Download buttons.
- Forecast: held-out accuracy now January–August 2025 (CalFresh 1.7% vs 1.4% naive, food bank 11.4% vs 10.4%); the county chart spans February 2023 – August 2025 with the test months shaded.
- Correlation Explorer: captions describe the February 2023 – August 2025 window, its four policy regimes and the 70-zip ranking.
- Scenario Analysis and Demographics: model description, limits and the poverty finding updated; removed the random-forest note.
- `test_dashboard.py`: checks the **2023–25** button. All 41 checks pass.

**Report update: Predictive Model Evaluation Report for 2023–2025** (`3fb5254`)
- Rewrote the evaluation report for Commit #41's models and added `reports/PredictiveModel_EvaluationReport.pdf`: model comparison, selection, feature importance, monthly bias, test error by zip group, policy-regime results, robustness checks, limitations and recommendations.
- New finding: one small zip code (92059, Pala) drives most of the food bank Random Forest's test error. Without it, error falls from 18.4% to 11.4%, close to the naive forecast (10.4%).

**Commit #41: Predictive modeling and validation rerun for 2023–2025** (`ae57d0a`)
- Removed `Predictive_Modeling.ipynb`; `Predictive_Modeling_Revised.ipynb` is now pipeline step 14 and `Model_Validation.ipynb` step 15.
- `Predictive_Modeling_Revised.ipynb`:
  - Uses LIHEAP for January 2023 to December 2025. `Predictive_Features.csv` has 2,968 zip-months (February 2023 to December 2025, 125 zip codes) and 60 columns; `Feature_Dictionary.csv` lists 56 features.
  - Seven policy indicators: Emergency Allotment and ABAWD periods, EA × LIHEAP, CalFresh and LIHEAP policy active, expected LIHEAP decrease, and any policy change that month.
  - New split: train February 2023 – December 2024 (23 months, 76% of rows), 12 expanding-window CV folds validating each month of 2024, test January – August 2025.
  - Charts: policy events are numbered markers with a key under the figure, and county totals are shown in millions.
  - Markdown and conclusions rewritten for the new results.
- `Model_Validation.ipynb` uses the same split, with the same chart changes, updated markdown and a summary section.
- Results (test MAPE):
  - CalFresh: naive 1.4%, best model Linear Regression without policy 1.7%.
  - Food bank: naive 10.4%; the CV pick (Random Forest with policy) 18.4%; Linear Regression without policy 11.4%.
  - Policy indicators changed test MAPE by −0.5 to +1.6 points. Error in the 2025 policy-change months (April, June, July) was within about 1 point of each model's overall error.
- `Segment Analysis by Demographics.ipynb`: markdown conclusions rewritten for 2023–2025, "Sururban" corrected to "Suburban", and `figures/Segment_Correlations.png` regenerated.

**Commit #40: Spatial map period label and report copy** (`f82e1ff`)
- `Spatial_Analysis.ipynb`: the map notes now read "January 2023–August 2025 monthly average" (fixes the known issue from Commit #38).
- The notebook now also copies `figures/maps/Spatial_Maps_All.pdf` to `reports/Spatial_Maps_Export.pdf`. Regenerated all maps.

**Commit #39: Correlation analysis rerun for February 2023 – August 2025** (`7653639`)
- Reran `Correlation_Analysis.ipynb` on 31 months with outcome data. Rewrote its markdown cells, made the time-series chart readable, and fixed a variable-name bug in the segment cell.
- Regenerated `Modeling/Zip_Correlation_Ranking.csv` (70 zip codes with at least 12 months for both programs), `Correlation_Heatmap.png`, `Scatter_LIHEAP_vs_Food_Assistance.png` and `TimeSeries_Policy_Annotations.png`.
- Results: CalFresh ρ 0.66–0.69 and food bank ρ 0.42–0.43 across lags; within-zip correlations −0.17 to −0.13 (CalFresh) and near zero (food bank); no zip code's correlation is significant after false-discovery adjustment.

**Report update: Correlation Statistical Report for February 2023 – August 2025** (`1f31c8e`, `3990657`)
- Updated `Correlation_by_Lag.png`, `Demographic_Tier_Correlations.png` and `Policy_Period_correlations.png`, rewrote the report for Commit #39's results, and updated `reports/Correlation_StatisticalReport.pdf`.

**Commit #38: Spatial analysis extended to January 2023 – August 2025** (`a6c0ae4`)
- `Spatial_Analysis.ipynb` now averages each zip code over January 2023 to August 2025 (32 months, when all three programs report) instead of January to July 2023.
- Known issue (fixed in Commit #40): `PERIOD` in the map function still read "January–July 2023 monthly average", so the notes on Maps 1–4 showed the old period.
- Regenerated `Spatial_Clusters.csv`, `Zip_Segments.csv` and all ten maps (PNG and PDF, plus `Spatial_Maps_All.pdf`).
- Results:
  - **Hot spots:** 7 combined hot spots: Boulevard (91905), Jacumba (91934), Warner Springs (92086), Borrego Springs (92004), Julian (92036) and San Diego 92102 and 92114. La Mesa (91941) and San Diego 92115 are no longer hot spots, and La Mesa is now a low outlier.
  - **Cold spots:** 16, along the North County coast and in northern San Diego. 92109, 92130 and 92010 are new.
  - **Moran's I:** LIHEAP 0.268 (p = 0.002), CalFresh 0.336, combined index 0.406 (both p = 0.001); food bank 0.041 (p = 0.167, not clustered). No zip code is a hot spot for two programs, and none is a hot spot for one program and a cold spot for another.
  - **Energy vs. food gaps:** 5 zip codes rank high on LIHEAP and low on food bank (Palomar Mountain, Rancho Santa Fe 92091, Pine Valley, San Diego 92119 and 92104). 2 rank the other way (Oceanside 92058, Alpine).
  - **Missing data:** 17 zip codes are missing at least one program, down from 21.
- The LIHEAP rate averages only months in which a zip code has a record, so zip codes with one or two enrollments (Rancho Santa Fe 92091, Pine Valley) can rank in the top quarter.

**Report update: Geographic Disparity Report for January 2023 – August 2025** (`6c2db69`)
- Rewrote the Geographic Disparity Report for Commit #38's results (summary, hot and cold spot tables, program patterns, energy and food gaps, data gaps) and updated `reports/Geographic_Disparity_Report.pdf`.

**Commit #37: Spatial analysis rerun and maps exported as PDF** (`e935759`)
- Reran `Spatial_Analysis.ipynb` on the rebuilt integrated data, still for January to July 2023. Hot and cold spots stayed the same (5 and 13); a few index values and p-values moved slightly.
- Each map is now saved as a 300 DPI PNG and a PDF in `figures/maps/`, and all ten are combined into `figures/maps/Spatial_Maps_All.pdf`.
- Regenerated `Assistance_Spatial_FUll.csv` (13,853 rows), which now carries LIHEAP enrollment for January 2023 to December 2025, and `Spatial_Clusters.csv`.

**Report update: Geographic Disparity Report figures refreshed** (`297577c`)
- Updated the changed values from Commit #37's rerun in `reports/Geographic_Disparity_Report.pdf`, and corrected the zip code counts: 103 of the 165 zip codes in the data have a boundary, 62 are PO box zip codes, and 7 more boundaries have no data, so 110 zip codes are mapped.

**Commit #36: Time-lag analysis rerun with January 2023 – December 2025 LIHEAP data** (`339d643`)
- `Notebook for Policy Annotations.ipynb`: `Policy_Annotations.csv` now runs from January 2018 to December 2025 (96 months), with entries for September to December 2025.
- `TimeLag_Generation.ipynb`: `LIHEAP_lags.csv` has 3,153 rows from February 2023 to March 2026 across 125 zip codes:
  - 2,169 rows have all three lags.
  - 702 core rows have zip-level gaps.
  - 173 start rows (February and March 2023) and 109 end rows (February and March 2026) can never be complete.
  - The markdown cells were rewritten for these numbers.
- `Merge LIHEAP and Policy Annotation.ipynb`:
  - Drops the 185 lag rows after December 2025, which have no policy annotation, before the merge. `TimeLag_PolicyAnnotated.csv` has 2,968 rows.
  - Known issue: the cell that loads the policy table sorts it without saving the result (`policy_annotation.sort_values(...)` needs `policy_annotation = `). The file is already in date order, so the change flags are correct.
- `TimeLag_PreliminaryCorrelations.ipynb` covers 31 months with outcome data (February 2023 to August 2025):
  - LIHEAP vs. CalFresh: Spearman ρ 0.65–0.70.
  - LIHEAP vs. food bank: ρ 0.40–0.44.
  - The ranges are similar in policy-stable and policy-change months.
  - Within-zip correlations are near zero (CalFresh about −0.13 at lag 3), so the link reflects geography rather than timing.
  - Regenerated the three time-lag figures and rewrote the conclusion.
- Updated `reports/Demographic_Summary_Report.pdf`:
  - The lowest-poverty zip code is 92131, not 92121.
  - 13 zip codes are top-coded on owner costs, not 8.
  - The county poverty rate fell from 12.6% to 10.3%.
  - Correlations were recomputed with LIHEAP for January 2023 to December 2025.

**Report update: TimeLag_Methodology for January 2023 – December 2025** (`d38a664`)
- Rewrote the time-lag methodology report with Commit #36's lag table, edge cases, policy flags and correlations, and updated `reports/TimeLag_Methodology.pdf`.

**Commit #35: Census pull notebook saved with its new outputs** (`9ebbdf0`)
- Saved `Census_Demographic_Pull.ipynb` with the outputs of the Commit #33 run; no code changes.

**Commit #34: Census and integrated data merge rerun** (`02e03af`)
- Reran `Merge of Census and Integrated Datasets.ipynb` with the new demographics:
  - `Assistance_Demographics_Master.csv` has 13,846 zip/month rows; the 2 rows with negative food bank pounds are dropped.
  - Regenerated `Zip_Code_Poverty_Rate.csv` and figures 1–4.
- Known issue: the LIHEAP panel title in `fig4_demographics_vs_assistance.png` still says "Jan-Jul 2023 only"; the title is hard-coded in the notebook.

**Commit #33: Census pull fixed for the 2019 vintage** (`4950ce1`)
- `Census_Demographic_Pull.ipynb`:
  - Rewrote `pull_vintage` so each pull asks only for the San Diego zip codes.
  - The 2019 ACS 5-year subject tables do not support the state-to-zip-code filter, so that year now falls back to a pull without the state filter; poverty and unemployment rates for 2019 are no longer missing.
  - Census "no estimate" codes are converted to missing values before the columns are converted to numbers.
  - Added `Low_Population_Flag` for zip codes with fewer than 500 residents, whose rates are too uncertain to compare.
- `Demographics_SD_ZipCode.csv` has 927 rows: 104 zip codes, data years 2018 to 2026. 2025 and 2026 use the latest published estimates (2020–2024).

**Commit #32: CalFresh, food bank and integration notebooks rerun with the full LIHEAP data** (`bd71f7a`)
- Reran `Calfresh Data Cleaning.ipynb` and `Food Banks Data Cleaning.ipynb`; their outputs (`CalFresh_cleaned.csv`, `FoodBank_cleaned.csv`) are unchanged.
- Reran `Coverage Matrix + Standardization of Data Sets.ipynb` with the January 2023 to December 2025 LIHEAP data:
  - The three-way overlap window is now January 2023 to August 2025 (32 months, up from 7). `TemporalCoverage_Matrix.csv` has 5,280 rows (165 zip codes × 32 months).
  - `Assistance_Integrated.csv` and `Zip_Month_Coverage_Matrix.csv` have 13,848 zip/month rows from January 2018 to December 2025, with LIHEAP enrollment in 2,644 of them. LIHEAP's September to December 2025 rows sit outside the overlap window because CalFresh and food bank data end in August 2025.
  - 2,342 of the 5,280 window cells (44.4%) have all three sources; LIHEAP is missing in 54.7% of cells, food bank in 38.2% (the same 63 zip codes every month) and CalFresh in 3.4%.
- Rewrote the DataIntegration_QualityAssessment report for the new window and updated `reports/DataIntegration_QualityAssessment.pdf`.
- The dashboard still reads `Spatial/Assistance_Spatial_FUll.csv`, which has LIHEAP for January to July 2023 only; pipeline steps 5 to 14 need rerunning to bring the new months into the dashboard and the models.

**Commit #31: September 2024 header fix and updated LIHEAP documentation** (`63218ad`)
- `Data Cleaning LIHEAP.ipynb`: the local `LIHEAP - SEPT 2024.csv` now has a corrected header (the column labeled Email Address held agency names, and the next four labels were out of order). The notebook relabels those columns only when a freshly downloaded export still has the old header.
- `LIHEAP - NOV 2023.csv` contained client email addresses; the column was deleted from the local file. The notebook never read it, so no output contains emails.
- Regenerated `LIHEAP_standardized_enrollment_counts.csv`.
- Updated `reports/LIHEAP_DataQualityReport.pdf` (new rows for the September 2024 header and the November 2023 emails) and `reports/LIHEAP_DataDictionary.pdf` (a note on the raw exports).
- Updated `documentation/LIHEAP_Dashboard_TechnicalDocumentation.docx` and `documentation/LIHEAP_Dashboard_UserGuide.docx` for the December 9–10 dashboard changes and the new LIHEAP pipeline.

**Commit #29: LIHEAP Data Dictionary and Data Quality Report rewritten** (`9f47ccc`)
- Rewrote both reports for the 2023–2025 data and updated `reports/LIHEAP_DataDictionary.pdf` and `reports/LIHEAP_DataQualityReport.pdf`.
- Data Quality Report: 11 issues with their fixes (renamed export columns, recovered zip codes, September 2024 headers, 295 exact duplicates, "$1,500.00"-style amounts, ZIP+4 codes, missing cities), plus updated missingness (97 of 125 zip codes miss at least one of 36 months) and outlier checks (bounds −7.5 and 20.5; 170 rows from 22 zip codes, all above the upper bound).
- Data Dictionary: Month Year now runs from 2023-01 to 2025-12, `Enrollment_Count` from 1 to 91, the outlier cutoff is 20.5, and the limitations explain that the earlier 73.7% unmappable figure was a pipeline error (now 1.6% excluded).

**Commit #28: LIHEAP cleaning finishing touches** (`ef68624`)
- `Data Cleaning LIHEAP.ipynb` also saves the zip × month counts as `data/LIHEAP/LIHEAP_standardized_enrollment_counts.csv`.

**Commit #27: LIHEAP data cleaning rebuilt from 36 monthly exports** (`b60ef56`)
- `Data Cleaning LIHEAP.ipynb` now combines the 36 monthly Power BI exports (`data/LIHEAP/LIHEAP - <MONTH> <YEAR>.csv`, January 2023 to December 2025) instead of reading `LIHEAP_2023_2025.csv`:
  - Maps each column's changing export names to one name. The zip code was renamed to "Post Code (Service Address)" in August 2023, which the old combined file never picked up, so every later record had lost its zip code.
  - Relabels the mislabeled September 2024 headers, drops 295 exact duplicate rows, strips "$" and commas from amounts, keeps the first five digits of ZIP+4 codes, and fills missing cities from each zip code's most common city (then the `zipcodes` package).
- Result: 21,522 of 21,877 records (98.4%) map to a San Diego County zip code, up from 26%; 355 are excluded (349 outside the county, 6 with no zip code).
- `LIHEAP_validated.csv` and `LIHEAP_enrollment_counts.csv` now cover all 36 months (2,644 zip × month rows); regenerated `choropleth_zip_values.csv` and `figures/liheap_choropleth.png`.
- The raw monthly exports are record-level data and stay out of the repository: `.gitignore` excludes `data/LIHEAP/LIHEAP - *.csv`, and the Data notes say where to get them.

**Commit #26: Technical documentation updated for the December 9–10 dashboard changes** (`7d5b460`)
- Updated `documentation/LIHEAP_Dashboard_TechnicalDocumentation.docx` from Commit #12 to Commit #25 (now 9 pages):
  - **Repository layout:** added `app/assets/`, `.streamlit/config.toml`, `.devcontainer/devcontainer.json` and `documentation/`; the `utils.py` row lists the DSA palette, `show_logo()`, `add_policy_lines()` and `actual_impact()` and no longer mentions the CSV download helper; lists the two optional notebooks, the findings deck and 41 test checks.
  - **Architecture:** new notes on the theme and logo, and on the written findings (Home, Demographics, Forecast) being fixed text that must be updated by hand.
  - **Data pipeline:** notes on `Predictive_Modeling_Revised.ipynb` and `Model_Validation.ipynb`, how Actual Impact is calculated (3 months before vs 3 months from the start month, ±5% threshold), and a refresh step for updating the written findings.
  - **Dependencies and deployment:** explains the `streamlit>=1.50` requirement, adds a GitHub Codespaces / dev container section and a tip on the local Deploy button error.
  - **Known issues:** four new rows: Actual Impact is a before/after comparison; the dev container installs only Streamlit; Streamlit older than 1.50 loses the theme; tables can still be downloaded from Streamlit's hover toolbar.
  - **New Section 9, "Dashboard changes, 9–10 December 2026":** one bullet per commit from #17 to #25.
- Known issue found while updating: `.devcontainer/devcontainer.json` installs from `requirements.txt` at the repository root, but the file is in `app/`, so a Codespace gets only Streamlit and the pages fail to import plotly and scikit-learn. Workaround: run `pip install -r app/requirements.txt` in the container.
- Not yet updated: Commit #13's changes (shared time period, quick-pick buttons) in the technical documentation, and the user guide (`LIHEAP_Dashboard_UserGuide.docx`), whose screenshots still show the old colors.

**Commit #25: CSV download buttons removed from the dashboard** (`2839d42`)
- Removed the "Download this data (CSV)" button from all eight pages: Map, Time Series, Policy Timeline, Correlation Explorer, Forecast, Scenario Analysis, Demographics and Policy Impact. Scenario Analysis also loses its "Download full results (CSV)" button.
- Removed the shared `download()` helper from `app/utils.py` and, on Time Series, the table that existed only to feed the button.
- Scenario Analysis "How this works": the uncertainty note now points to the 90% ranges on the Forecast page instead of the downloaded file.
- Data tables, charts and filters are unchanged; all 41 dashboard tests pass.

**Commit #24: Findings slide deck added to `reports/`** (`5c58be2`)
- Added `reports/LIHEAP_Food_Assistance_Findings.pdf`, a PDF export of the "LIHEAP and Food Assistance Findings" Google Slides deck (14 slides).
- Order: title and roadmap; steps 1–4 (cleaning, merging, context, the five tests); step 5 (dashboard); three findings slides (LIHEAP vs CalFresh, food bank link by poverty, hot and cold spots); conclusions; next steps; Appendix A and B with every coefficient, sample size and p-value.
- Main revisions before export:
  - Findings slides rewritten around what each result means for outreach: LIHEAP shows where food need is, not when it will rise; the food bank link holds only in high-poverty zip codes; CalFresh shows no significant differences by demographic group.
  - Step 2 now gives the unmappable LIHEAP records as a count: 13,961 of 18,940 (74%), of which 13,854 have no zip code and 107 fall outside the county.
  - Step 4 cut to one slide listing each method and the question it answers; the detailed results moved to the appendix so each finding is stated once in the main deck.
  - Conclusions slide rebuilt as four aligned cards (CalFresh link, food bank link by poverty, where not when, hot spots) with a bottom-line band; the forecast figure was removed as not relevant.
  - Hot-spot map: all five hot spots numbered, the three low outliers (Alpine, Pine Valley, Palomar Mountain) labeled, all 14 no-data zip codes labeled ND1–ND14, and a "No data" key added. Five ND labels (ND2, ND5, ND7, ND10, ND12) were missing from the exported map image because `Spatial_Analysis.ipynb` draws labels inside the urban zoom box only on its detail panel; they were placed on the slide from the zip boundaries in `data/Spatial/SD_Zipcodes.geojson`.
  - Next steps now cover the zip code gaps in both LIHEAP (107 zip codes) and food bank (63) data.

**Dashboard conclusions match the data** (`860a045`)
- Checked every key finding against the data the app uses and corrected the ones that overstated it:
  - Correlation finding now adds that part of the link reflects zip code size: per household, ρ ≈ 0.5 for CalFresh and ≈ 0.35 for food bank.
  - Poverty-group finding reworded. With zip codes split into poverty thirds, the food bank link is −0.04 / 0.44 / 0.57 (low / middle / high), so it is absent in low-poverty zips rather than limited to high-poverty ones. The CalFresh link (0.54 / 0.51 / 0.70) is present in every group and strongest in high-poverty zips, not "similar across groups".
  - Forecast finding now says adding LIHEAP does not improve accuracy. In time-ordered cross-validation the CalFresh model's log error is 0.256 without LIHEAP and 0.288 with it; food bank is 0.314 vs 0.316. On the held-out months, repeating last month's CalFresh value (3.4% error) beat the model (7.2%).
- Home page disclaimer now lists the models' actual inputs: LIHEAP enrollment over the previous three months, last month's CalFresh dollars or food bank pounds, and zip-code demographics.
- Applied the same corrections to the Demographics page's "About this view" note and the Forecast page's "How good is it?" box.
- The CalFresh drop when Emergency Allotments ended (39%, $109.3M in March 2023 to $66.7M in April 2023) was confirmed and left unchanged.
- All 41 checks in `test_dashboard.py` pass.

**Commit #23: Forecast model disclaimer on the home page** (`ad969a0`)
- Added an **About the forecast models** section between Filters and Key findings, listing the random forest model for CalFresh dollars, the linear regression model for food bank pounds, and the February–August 2023 training window, which reflects the limits of the zip-level LIHEAP data.

**Commit #22: Model validation and revised predictive modeling notebooks** (`bbe89e8`)
- Added `notebooks/Model_Validation.ipynb` and `notebooks/Predictive_Modeling_Revised.ipynb`, recovered from the pre-repository project folder. Both already use the `../data/<subfolder>/` paths.

**Streamlit Community Cloud deployment** (`806d487`)
- `app/requirements.txt` now requires `streamlit>=1.50`, because the app uses `st.logo(size=...)`, `width="stretch"` buttons and the sidebar theme. Removed the scikit-learn version-pin comment, since the app retrains its models when versions differ.
- `load_geojson()` in `app/utils.py` reads the zip boundaries as UTF-8, so the map loads the same on Windows and Linux.
- `.gitignore` now excludes virtual environment folders (`.venv/`, `venv/`).
- Deployed the dashboard to Streamlit Community Cloud with main file `app/Home.py` and Python 3.12. The local **Deploy** button failed because the app had been started from an old copy outside the repository; see Troubleshooting.

**Dev container** (`0e75185`)
- Added `.devcontainer/devcontainer.json` for GitHub Codespaces and VS Code dev containers.

**Commit #21: Data Science Alliance logo in the sidebar**
- Added the San Diego Data Science Alliance logo to the top of the left sidebar on every page, above the page menu and filters. The white "DATA SCIENCE ALLIANCE" logo shows when the sidebar is open and the white "DSA" initials when it is collapsed; both link to datasciencealliance.org.
- Added `app/assets/` with `DSA_Logo_White_Inline.svg` and `DSA_Logo_White_Initials.svg`, copied from datasciencealliance.org (artwork unchanged; viewBox trimmed to remove empty margins).
- Added `show_logo()` to `app/utils.py`; `Home.py` and every page call it right after `st.set_page_config`. Scenario Analysis now imports `utils` for this.
- All 41 checks in `test_dashboard.py` pass.

**Commit #20: Scenario Analysis headline row fits on screen**
- Made the five headline numbers on Scenario Analysis slightly smaller (1.6rem), with smaller labels and percentages, and let long labels wrap onto two lines so every column can be read.
- Added changelog entries for Commits #17 to #20.

**Commit #19: Scenario Analysis compares estimates with what actually happened**
- Added a **What actually happened** column before the estimates, so the row reads: What actually happened in Aug 2023, Estimate with actual enrollment, Estimate with ±X% enrollment, Difference, Zip codes affected. The "Estimate with actual enrollment" box also shows how far it is from what happened.
- Difference now shows the sign before the unit (−$487,144 instead of $-487,144).
- "Zip codes affected" (`app/scenario.py`) now counts only zip codes whose estimate moves by at least $1 or 1 lb, so repeat runs no longer flip between counts because of rounding.

**Commit #18: Policy lists, expected vs actual section and Forecast what-if columns**

*Time Series*
- Each "Policy changes on this chart" section is now a heading followed by a numbered list, one policy per line in date order, with its month and expected effect.

*Policy Timeline*
- New **Expected Effect vs Actual Impact** section under the "Policy changes over program totals" table. It explains that Expected Effect is what the policy was expected to do when it was passed and Actual Impact is what the data shows, and lists the rule: +5% or more is Raised Benefits, −5% or more is Decreased Benefits, and anything in between, or no data around the date, is Effect of Policy Change is Unclear.
- The **Policy details** table now has **Actual Impact** and **Monthly avg: 3 mo before → 3 mo after** columns, worked out for each row's own program.

*Forecast*
- "What if a zip code had more or fewer LIHEAP enrollees?" now shows four columns under the zip code and household inputs: **What actually happened in Aug 2023**, **Aug 2023 forecast, actual enrollment**, **Aug 2023 forecast, your numbers** and **90% range for your forecast**.

**Commit #17: Data Science Alliance colors, clearer filters, policy markers and demographic groups**

*Color scheme*
- Added `.streamlit/config.toml` (repository root, with a copy in `app/.streamlit/`) with a theme matched to the San Diego Data Science Alliance website: navy text (#192147), royal-blue accents (#38499C), an off-white page, a navy sidebar with gold highlights, and the Barlow font. The navy sidebar and Barlow font need a recent Streamlit (`pip install -U streamlit`).
- Program colors are now deeper shades of the DSA blue, lavender and gold (LIHEAP #38499C, CalFresh #6B55A0, food bank #C08A2C). Charts, the map's color scale and the Scenario Analysis increase/decrease colors use the same palette. `app/utils.py` holds it in `DSA`, `EXPECTED` and `POLICY_LINE`.

*Filters (`app/utils.py`)*
- The policy regime, city and zip code menus now say "select one or more; blank = all", show "Choose one or more" when empty, and have help text. A tip under them explains how to add or remove choices.

*Time Series*
- The red dotted policy lines are now navy, with a numbered badge on each line, a legend entry ("Policy change took effect") and an info box explaining that a line shows when a policy took effect, not that it caused the change.
- "Change over the selected period" now shows **Before**, **After** and **Change** under each program (for example, CalFresh Before $32,511,065 in Jan 2020, After $73,821,543 in Aug 2025, +127.1%).

*Policy Timeline*
- Expected effect labels now read **Effect Unclear**, **Expected to Raise Benefits** and **Expected to Decrease Benefits** on every page.
- The "Policy changes over program totals" table has a new **Actual Impact** column and a **Monthly avg: 3 mo before → 3 mo after** column. Actual Impact compares the program's average monthly total in the 3 months before a policy with the 3 months starting that month, using the same zip codes in both windows (`actual_impact()` in `app/utils.py`).

*Demographics*
- New "How the groups are made" section near the top: numbered steps explaining that zip codes are ranked by the chosen measure and cut into equal-sized groups, and that Low/High describe the neighborhood, not the amount of assistance.
- A dot chart shows every zip code along the measure with dashed lines at the group cut-offs.
- A table gives each group's range, its median and three example zip codes near the middle of the group. Groups use light-to-dark navy shades, also used in the scatter plot.

*Other pages*
- Correlation Explorer, Forecast and Scenario Analysis marker lines are navy instead of red, and Policy Impact's before/after shading uses DSA periwinkle and gold.

*Testing*
- All 41 checks in `test_dashboard.py` pass after each of Commits #17 to #20.

**Commit 15: Documentation**
- Created documentation folder and included the files "LIHEAP_Dashboard_UserGuide.docx" and "LIHEAP_Dashboard_TechnicalDocumentation.docx"

**Commit #14: Data Sync**
- Set the data files in ACS and Archive Folder to match what is in the google drive 


**Commit #13: Dashboard fixes and clearer demographic groups**

*Time period filter (`app/utils.py`)*
- Fixed the default time period. Every page now opens with all months that have data, instead of page-specific defaults (Map and Demographics opened at Jan–Jul 2023, Policy Timeline at Jan 2019–Aug 2025, other pages at Jan 2022–Dec 2024).
- One time period is now shared across all pages, so a range chosen on one page carries over to the next.
- Added three quick-pick buttons under the slider: **All** (every month), **2023** (Jan–Dec 2023, the year with zip-level LIHEAP data) and **1 year** (the latest 12 months).

*Page updates*
- **Demographics:** the "Drill down into one group" section now explains what the groups mean. Zip codes are ranked by the chosen measure and split into thirds, quarters or fifths of about equal size (Low / Middle / High, or Lowest to Highest). A new table shows each group's range, its typical (median) zip code and how many zip codes it holds.
- **Policy Impact:** removed the histogram of zip-code changes. A caption now gives the median zip-code change and how many zip codes rose, above the table sorted from largest fall to largest rise.
- **Map:** the top metric now reads "Highest zip code", with its city and value underneath.
- **Forecast:** the 90% range for a what-if forecast uses compact numbers (for example $1.2M) so it fits on one line.

*Documentation and testing*
- Added dashboard screenshots to `docs/images/` (`fig00_architecture.png` to `fig11_policy_impact.png`) for the user guide.
- `test_dashboard.py` now checks that the **2023** button sets Jan–Dec 2023, that the period carries over from Time Series to Policy Timeline, and that **All** resets it.

**Commit #12: All eight dashboard components**

*New pages*
- **Map (component 1):** shades each zip code by one of nine metrics: LIHEAP, CalFresh and food bank totals or per household, poverty, unemployment and rent. Shows the top zip code, the county median and a table that includes PO-box zips with no boundary.
- **Time Series (component 2):** a separate chart for each program with its own labeled month axis, totals or per 1,000 households, optional policy-change lines, and percentage change over the selected period.
- **Policy Timeline (component 3):**
  - One tab per program shows when each policy was in effect, coloured by expected effect.
  - A program-totals chart marks each policy with a numbered badge (same-month policies share a badge) that matches a list underneath. A "Highlight a policy" option shades one policy's window.
- **Correlation Explorer (component 4):**
  - Controls for lag (0–3 months), outcome, totals vs per household, Spearman vs Pearson, and policy regime.
  - Shows the correlation with a 95% confidence interval and a one-dot-per-zip scatter with a trend line and readable log axes.
  - Also shows which lag is strongest, a comparison across policy regimes, and the zip correlation ranking.
- **Forecast (component 5):**
  - County actual vs predicted, and each zip code's actual vs predicted with 90% ranges.
  - Held-out accuracy compared with the "same as last month" baseline.
  - A step-by-step "What if a zip code had more or fewer LIHEAP enrollees?" tool that labels inputs by month (for example "Households enrolled in Jul 2023").
- **Demographics (component 7):** splits zip codes into thirds, quarters or fifths by poverty, unemployment, rent, share aged 65+ or single-parent households. A separate chart per program has clear per-household axis labels and value labels, followed by a scatter of every zip code and a drill-down table for one group.
- **Policy Impact (component 8):**
  - Before vs after comparison for any policy change, with a 1–6 month window.
  - Uses only zip codes with data in both windows. Each program's chart shows dashed before and after averages next to the percentage change.
  - A "Read with care" note appears when the trend inside the window runs against the average (for example, LIHEAP rose 15.1% on average after Emergency Allotments ended but was falling by June 2023).
  - Includes the spread of changes across zip codes.

*Shared features*
- Added `app/utils.py` with shared data loading and sidebar filters for program type, time period, policy regime, city and zip code.
  - Filters carry over between pages, and there is a button to clear them.
  - Every page has a CSV download button.
  - It also holds shared chart styling: clean axes and readable number labels such as $10K, $1M and 6M lb.
- Rewrote `Home.py` as an overview with readable headline numbers (for example "92 months of data, Jan 2018 – Aug 2025" and "7 months of LIHEAP data, Jan – Jul 2023"), a page guide, how the filters work, key findings and data sources.
- Added `data/Spatial/SD_Zipcodes_simplified.geojson`, a lighter (121 KB) copy of the zip boundaries so the map loads quickly.

*Scenario Analysis updates*
- Moved the program, month and "Change in LIHEAP enrollment (%)" slider from the sidebar into a box at the top of the page; zip-code options are in an expandable section.
- Cached the sensitivity curve, so moving the slider updates in under a second (it took about 5 seconds before).

*Testing*
- Added `test_dashboard.py`, which opens every page and changes its main filters and controls without a browser (`python test_dashboard.py`). All 38 checks pass.

**Commit #10: Streamlit dashboard (`app/`)**
- Created the `app/` folder for the dashboard: `Home.py` (entry page), `pages/6_Scenario_Analysis.py` (component 6), `requirements.txt` and `models/`.
- Moved `scenario.py` and `train_models.py` into `app/`. Their file paths now resolve from the script's own location, so they work from any folder and on Streamlit Community Cloud.
- Fixed bugs in `train_models.py` (`FoodBank_lag1` column name, `feature_names_out` argument) and `scenario.py` (`run_scenario` indentation, sensitivity range now −50% to +100%, "CalFresh dollars" label).
- `scenario.py` now trains the models automatically the first time the app runs, or if the saved models can't be loaded.
- Made the scenario page easier to present:
  - Plain-language labels and a takeaway box that states the result in one sentence.
  - Sensitivity chart on a fixed ±10% axis with a "Your scenario" marker.
  - Zip chart with city names, colors for increases and decreases, and the largest changes at the top.
  - A simpler results table (the CSV download keeps every column) and a "How this works" section.
- Zip codes now show their city, including the 32 PO-box zips (labeled "PO box"), using `data/Spatial/Assistance_Spatial_FUll.csv`.
- Added a "Running the dashboard" section to this README.
- `.gitignore` now excludes trained model files (`app/models/*.joblib`) and Python cache (`__pycache__/`).

**Commit #9: README update**
- Updated the README to reflect the reorganization in Commits #6 to #8, and made a small fix to `scenario.py`.

**Commit #8: Folder reorganization**
- Moved the 14 notebooks into `notebooks/` and grouped `data/` into subfolders by source and pipeline stage (`LIHEAP/`, `CalFresh/`, `Food Bank/`, `ACS/`, `Integrated/`, `Policy_TimeLag/`, `Spatial/`, `Modeling/`).
- Updated every notebook's data and figure paths (`../data/<subfolder>/...`, `../figures/...`).
- Added `scenario.py`, the scenario engine for "what if LIHEAP enrollment changes by X%?" forecasts, and updated the data path in `train_models.py`.

**Commit #7: Model training script**
- Added `train_models.py`, which fits the deployment models (Random Forest for CalFresh, Linear Regression for food bank) from `Predictive_Features.csv` and saves them for the dashboard.

**Commit #6: Data folder**
- Moved all datasets (CSV, Excel, GeoJSON) from the repository root into `data/`.
- Updated every notebook to read and write datasets in `data/` and to save charts in `figures/` (spatial maps in `figures/maps/`).
- Updated the README's pipeline and layout sections.

**Commit #5: Predictive modeling (checkpoint 8)**
- Completed `Predictive_Modeling.ipynb` with the modeling part of the project. Two regression problems predict CalFresh dollars and food bank pounds one month ahead for each zip code.
- Trained three model types (linear regression, random forest, histogram gradient boosting), each with and without the Emergency Allotment policy indicators.
- Tuned and validated with expanding-window time-series cross-validation (train on earlier months, validate on the next). February–June 2023 is used for training and July–August 2023 is held out as the test set.
- Added evaluation against a naive "same as last month" baseline:
  - Metrics by policy regime (Emergency Allotment transition vs post-transition).
  - 90% prediction intervals.
  - Residuals around policy dates.
  - Permutation feature importance, and whether policy indicators improve accuracy.
- Added conclusions for both targets and recommendations for handling future policy changes.

**Commit #4: Feature engineering**
- Added `Predictive_Modeling.ipynb` with the feature-engineering steps:
  - LIHEAP lags (t-1 to t-3).
  - Outcome history.
  - Census demographic indicators.
  - Temporal and year-over-year features.
  - Policy-change indicators.
  - Interaction terms.
  - Consistent missing-value handling.
- Added its outputs: `Predictive_Features.csv` (the modeling dataset) and `Feature_Dictionary.csv` (a description of every feature).

**Commit #2: Project deliverables added to `reports/`**
- Replaced the three Word documents (`DataIntegration_QualityAssessment`, `Demographic_Summary_Report`, `TimeLag_Methodology`) with PDF versions.
- Added eight more deliverables as PDFs: `LIHEAP_DataDictionary`, `LIHEAP_DataQualityReport`, `Policy_Changes_Inventory`, `Policy_Impact_Assessment`, `Policy_Timeline_Visualization`, `External_Factors_Log`, `Geographic_Disparity_Report` and `Spatial_Maps_Export`. These join `Correlation_StatisticalReport`, which was added in Commit #1.
- `reports/` now holds all 12 project deliverables as PDFs that can be viewed directly on GitHub.
- Updated the README's repository layout to list each report.

**Commit #1: Analysis pipeline**
- Added the 13 analysis notebooks, the CSV/GeoJSON data they use, figures (`figures/`, including spatial maps in `figures/maps/`) and the initial reports.
- Added `.gitignore` to exclude secrets (`.env`), oversized files and record-level LIHEAP data.

**Initial commit**
- Created the repository with `README.md` and `.gitattributes`.
