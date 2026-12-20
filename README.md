**Lucas Diiorio · ECON 5200 · Final consulting project · 2005–2016**

[Youtube Presentation](https://youtu.be/8tRJ1bdU5uY) · [Explore the Streamlit dashboard](https://final-project-econ5200-tpgoeptrdqpytktlkifl5k.streamlit.app/) · [Open the main analysis in Colab](https://colab.research.google.com/github/LucasDiiorio/Final-Project-Econ5200/blob/main/ECON5200_Puerto_Rico_Debt_Crisis_Analysis__1.ipynb) · [Run the validation notebook](https://colab.research.google.com/github/LucasDiiorio/Final-Project-Econ5200/blob/main/Validate_Analysis.ipynb) · [Peer Q&A](https://github.com/LucasDiiorio/Final-Project-Econ5200/issues)

## Should government employment dependence determine recovery priorities?

Puerto Rico’s Department of Economic Development and Commerce (DDEC) faces a choice about where to begin recovery assessments. Between 2013 and 2016, San Juan lost about **6,471 private jobs**, or **3.48%** of its private employment. Florida, Puerto Rico, lost about **155 jobs**, or **23.30%**. A ranking based on the number of jobs lost puts San Juan first. A ranking based on the percentage decline puts Florida first.

**Recommendation.** DDEC should review municipalities near the top of either ranking and check whether the losses persisted. Government employment dependence alone is an unreliable basis for priority.

## What the analysis found

Did the 2014 escalation of Puerto Rico’s debt crisis cause greater private job losses in municipalities that depended more heavily on government employment?

| Measure | Result |
| --- | ---: |
| Estimated relative change in private employment, higher versus lower exposure | **−1.11%** |
| 95% confidence interval | **−6.17% to +4.23%** |
| Difference-in-differences p-value | 0.6742 |
| Proposed threshold for prioritizing higher-exposure municipalities | −3.00% |
| Joint quarterly pre-trend test | F(35, 76) = 1.7288, p = 0.0241 |

The interval includes both a loss exceeding the proposed 3% threshold and a gain. The employment gap also varied before 2014. That makes it difficult to separate the effect of the escalation from differences in the groups’ underlying growth.

Across the 77 municipalities, annual average private employment fell by **13,712 jobs** from 2013 to 2016. San Juan and Carolina, both in the lower-exposure group, accounted for **51.2% of gross losses** before gains elsewhere offset some of the decline. Four of the five steepest percentage declines occurred in higher-exposure municipalities. These patterns explain why the recommendation considers both the scale and the local severity of job losses.

## Video presentation

[**A Nation’s Debt Without a Nation’s Powers**](https://youtu.be/8tRJ1bdU5uY) · 5 minutes · Unlisted YouTube video

The presentation uses one sensitivity chart to explain how assumptions about employment growth affect the proposed 3% decision threshold.

## Reproduce the analysis in Colab

1. Open the [main analysis notebook](https://colab.research.google.com/github/LucasDiiorio/Final-Project-Econ5200/blob/main/ECON5200_Puerto_Rico_Debt_Crisis_Analysis__1.ipynb). Use the filename ending in `__1.ipynb`. The similarly named file without that suffix is an earlier version.
2. Start a fresh runtime and choose **Runtime → Run all**. The notebook checks for `analytical_panel_2005_2016.csv` in `data/` or the working directory. If needed, it retrieves the [2005–2016 data archive](./puerto_rico_backup_2005_2016-2.zip). If the download fails, upload that archive to Colab’s Files pane under its original name and rerun the data cell.
3. Confirm **3,696 observations**, **77 municipalities**, a coefficient of **−0.011131** and a municipality-clustered standard error of **0.026377**.
4. Open the [validation notebook in Colab](https://colab.research.google.com/github/LucasDiiorio/Final-Project-Econ5200/blob/main/Validate_Analysis.ipynb) and choose **Runtime → Run all**. The final cell should print `All validation checks passed.`

## Python module and validation notebook

[**analysis.py**](./analysis.py) contains the reusable statistical functions. It reads the panel, checks the employment counts, reconstructs exposure groups, estimates the two-way fixed effects model and quarterly event study, runs the joint Wald F-test, and calculates counterfactual estimates and confidence intervals.

[**Validate_Analysis.ipynb**](./Validate_Analysis.ipynb) shows the verification steps and their outputs. It checks the following results against the original notebook or an independent calculation.

| Check | Evidence of agreement |
| --- | --- |
| Panel and exposure | 39 higher-exposure and 38 lower-exposure municipalities, each observed for 48 quarters |
| Baseline model | The direct change in group means reproduces the regression coefficient. All 13 exported fields match. |
| Quarterly event study | All 47 estimated coefficients match differences calculated directly from group means. |
| Joint Wald F-test | 60.508187 divided by 35 gives F = 1.728805. The F(35, 76) reference distribution gives p = 0.024089. |
| Sensitivity checks | All eight observation windows, the exclusion of Ciales and three observed covariate benchmarks reproduce the reported results. |
| Dashboard calculations | All nine estimates, conditional intervals and policy threshold checks match Table 15C. |

Both files are in the **repository root**. In a fresh Colab session, the validation notebook can recreate the module from its embedded source. To test the exact file committed to GitHub, run the notebook from a fresh local clone. The notebook checks `src/analysis.py` first, then `analysis.py` in the root. Confirm that the output shows `Testing analysis.py` and `Matches the source cell True`.

### Run the module locally

The following commands use Git, Python 3.12 and a macOS or Linux terminal. The module requires NumPy, pandas, SciPy and statsmodels. JupyterLab and ipykernel support local notebook execution.

```bash
git clone https://github.com/LucasDiiorio/Final-Project-Econ5200.git
cd Final-Project-Econ5200
python3 -m venv .venv
source .venv/bin/activate
python -m pip install numpy pandas scipy statsmodels jupyterlab ipykernel
python analysis.py --data puerto_rico_backup_2005_2016-2.zip
```

The command reads the archived panel directly. To retrieve the data from GitHub when no local panel or archive is available, run `python analysis.py --download`.

| File in `analysis_output/` | Contents |
| --- | --- |
| `results.json` | Model estimates and dashboard inputs at full precision |
| `event_study_results.csv` | Quarter, event time, coefficient, clustered standard error, confidence limits and p-value |
| `joint_pretrend_test.csv` | Wald statistic, F-statistic, degrees of freedom and p-value |
| `scenarios.csv` | Nine counterfactual estimates, intervals and threshold comparisons |

Run `jupyter lab Validate_Analysis.ipynb` from the repository root to inspect the checks locally. The first cell reports package versions. The module writes replication files to a separate folder, leaving the dashboard’s [saved results](./results.json) unchanged.

## Data and research design

The [U.S. Bureau of Labor Statistics Quarterly Census of Employment and Wages](https://www.bls.gov/cew/) provides employment counts by municipality and ownership. The analysis excludes Culebra because some private employment counts were suppressed. The [exploratory notebook](./Final_Project_EDA_Polished.ipynb) documents the preliminary analysis.

| Design choice | Implementation |
| --- | --- |
| Outcome | Natural log of average monthly private employment in each quarter |
| Exposure | Average quarterly share of territorial and municipal jobs in total covered employment, 2010–2012. Government jobs equal total jobs less private and federal jobs. |
| Groups | At or above the unrounded median share of approximately 33.62% versus below it |
| Periods | 2005 Q1–2013 Q4 before the escalation and 2014 Q1–2016 Q4 afterward |
| Estimator | Difference-in-differences with municipality and calendar-quarter fixed effects |
| Inference | Standard errors clustered by municipality |
| Event-study reference | 2013 Q4 |

Both groups experienced the crisis. The model estimates the difference between the groups’ changes in log private employment. It cannot measure the total effect of the crisis across Puerto Rico.

## Threats to identification

**Parallel trends are the main concern.** A causal interpretation requires both groups to have followed parallel paths in mean log private employment without the 2014 escalation. If higher-exposure municipalities would have lost jobs faster anyway, the model would overstate the additional loss attributable to the escalation.

| Notebook check | Result | Interpretation |
| --- | --- | --- |
| Quarterly pre-trends, Table 2Q | Joint p = 0.0241 | The earlier employment gap varied even though each individual 95% interval included zero. |
| Exclude Ciales, Table 2Q | Joint p = 0.0337 | Removing one municipality with severe earlier losses leaves evidence of different pre-trends. |
| Eight starting years, Tables 2R–2S | Estimates range from −1.13% to −0.47% | Every interval contains zero and the proposed −3% threshold. |
| Start in 2010, Tables 2R–2S | Estimate −0.74%, joint p = 0.3186 | The shorter window tests fewer quarters. Failure to reject does not establish parallel trends. |

## Explore a counterfactual scenario

Use the [Streamlit dashboard](https://final-project-econ5200-tpgoeptrdqpytktlkifl5k.streamlit.app/) to change how much faster or slower private employment would have grown in higher-exposure municipalities without the escalation. The slider updates the estimate, the confidence interval and the policy comparison.

| Assumed relative growth without escalation | Estimated relative change | Conditional 95% interval |
| ---: | ---: | ---: |
| −5.00% | +4.10% | −1.23% to +9.71% |
| 0.00% | −1.11% | −6.17% to +4.23% |
| +2.00% | −3.05% | −8.01% to +2.18% |
| +5.00% | −5.82% | −10.64% to −0.74% |

At **0%**, the dashboard reproduces the baseline estimate. At **+2%**, the estimate crosses the proposed 3% loss threshold, but the interval still includes zero. Each interval treats the selected growth assumption as fixed.

### Run the dashboard locally

From the repository root with the virtual environment active, install the [dashboard dependencies](./requirements.txt) and launch [app.py](./app.py).

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed in the terminal. Set the slider to 0% and then +2% to compare the displayed results with the table above. The app reads `results.json` beside `app.py`. The dashboard requirements file covers the app. The analysis packages are listed separately in the module instructions above.

## AI methodology appendix

The [AI methodology appendix](./Diiorio_ECON5200_AI_Appendix.pdf) documents three P.R.I.M.E. exchanges. Each entry explains what was checked and how the evidence shaped the interpretation.

1. **Employment volatility.** Distinguish differences across municipalities from fluctuations within each municipality, then check sensitivity to extreme starting values.
2. **Joint Wald F-test.** Reproduce the conversion from the Wald statistic to the F-statistic and verify the reference distribution used for the p-value.
3. **Streamlit dashboard.** Compare the estimates, intervals and policy thresholds with the notebook across nine scenarios.

## Adversarial Q&A

[Open a GitHub Issue](https://github.com/LucasDiiorio/Final-Project-Econ5200/issues/new) to question the identification strategy, a specific result or the recovery recommendation. Please include the relevant notebook table, model specification or dashboard setting so the response can address the evidence directly.

[Open questions](https://github.com/LucasDiiorio/Final-Project-Econ5200/issues?q=is%3Aissue%20is%3Aopen) · [Closed discussions](https://github.com/LucasDiiorio/Final-Project-Econ5200/issues?q=is%3Aissue%20is%3Aclosed)
