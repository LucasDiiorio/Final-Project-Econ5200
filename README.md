[README.md](https://github.com/user-attachments/files/36622488/README.md)# Puerto Rico’s Debt Crisis and Private Employment

**Lucas Diiorio** · ECON 5200 · Final Consulting Project · 2005–2016

[Watch the five-minute presentation](https://youtu.be/8tRJ1bdU5uY) · [Explore the Streamlit dashboard](https://final-project-econ5200-tpgoeptrdqpytktlkifl5k.streamlit.app/) · [Run the analysis in Colab](https://colab.research.google.com/github/LucasDiiorio/Final-Project-Econ5200/blob/main/ECON5200_Puerto_Rico_Debt_Crisis_Analysis__1.ipynb) · [Peer Q&A](https://github.com/LucasDiiorio/Final-Project-Econ5200/issues)

## Should government employment dependence determine recovery priorities?

Between 2013 and 2016, San Juan lost about **6,471 private jobs**, or **3.48%** of its private employment. Florida, Puerto Rico, lost about **155 jobs**, or **23.30%**. San Juan experienced the largest loss in jobs. Florida experienced the steepest percentage decline.

**Recommendation for Puerto Rico’s Department of Economic Development and Commerce (DDEC)**

Rank municipalities by both the number of private jobs lost and the percentage decline in local private employment. Review municipalities near the top of either list for evidence of continuing distress. Government employment dependence alone is too weak a basis for allocating recovery assistance.

## Video Presentation

[A Nation’s Debt Without a Nation’s Powers | ECON 5200](https://youtu.be/8tRJ1bdU5uY) · 5:00 · Unlisted YouTube video

The presentation explains the proposed 3% loss threshold and shows how the estimate changes under different assumptions about employment growth without the crisis escalation.

## What the analysis found

Did the 2014 escalation of Puerto Rico’s debt crisis cause a larger decline in private employment in municipalities that depended more heavily on government jobs?

Under the parallel trends assumption, the estimated relative change in private employment was **−1.11%** for higher-exposure municipalities compared with lower-exposure municipalities. The **95% confidence interval runs from −6.17% to +4.23%**. It includes both zero and the proposed threshold of a 3% additional loss. The estimate is too imprecise to rule out substantial harm or establish that the threshold was reached.

The municipal data help explain the recommendation. Across the 77 municipalities, annual average private employment fell by 13,712 jobs from 2013 to 2016. San Juan and Carolina accounted for 51.2% of gross losses, which count declines before offsetting gains elsewhere. Both were in the lower-exposure group. Four of the five steepest percentage declines occurred in the higher-exposure group. These figures describe where losses occurred. They do not establish what caused them.

## Data and research design

The [U.S. Bureau of Labor Statistics Quarterly Census of Employment and Wages](https://www.bls.gov/cew/) provides employment counts by municipality and employer ownership. The balanced panel contains **3,696 observations** across **77 municipalities** and **48 quarters**. Suppressed private employment counts prevented inclusion of Culebra for the full period.

| Design choice | Implementation |
| --- | --- |
| Outcome | Natural log of the average monthly number of private jobs in each quarter |
| Exposure | Average quarterly share of covered jobs in territorial and municipal government during 2010–2012, calculated by subtracting private and federal jobs from total jobs and dividing by total jobs |
| Groups | 39 municipalities at or above the unrounded median share and 38 below it |
| Comparison periods | 2005 Q1–2013 Q4 and 2014 Q1–2016 Q4 |
| Method | Difference-in-differences with municipality and calendar-quarter fixed effects |
| Uncertainty | Standard errors clustered by municipality |

The model compares the change in log private employment in the higher-exposure group with the change in the lower-exposure group. Both groups experienced the crisis. This design can estimate a differential effect under its assumptions, but it cannot measure the total effect on Puerto Rico.

## Threats to identification and robustness

**Parallel trends are the main concern.** A causal interpretation requires the two groups to have followed parallel paths in log private employment without the 2014 escalation. If higher-exposure municipalities would have declined faster anyway, the model could overstate the additional loss caused by the crisis.

| Check | Notebook result | Implication |
| --- | --- | --- |
| Quarterly pre-trends, Table 2Q | Joint Wald F-test, p = 0.0241 | The pre-2014 gap varied more than the constant-gap hypothesis would predict. |
| Exclude Ciales, Table 2Q | Pre-trend p = 0.0337 | Removing a municipality with severe earlier losses leaves evidence of different pre-trends. |
| Vary the starting year, Tables 2R–2S | Across eight windows, estimates range from −1.13% to −0.47%. Every 95% interval includes zero and −3%. | The sign is stable, but the policy decision remains uncertain. |
| Start in 2010, Tables 2R–2S | Estimate of −0.74% and pre-trend p = 0.3186 | The shorter window tests fewer quarters. Failure to reject does not establish parallel trends. |

## Explore a counterfactual scenario

Open the [interactive dashboard](https://final-project-econ5200-tpgoeptrdqpytktlkifl5k.streamlit.app/) and move the slider. It sets how much faster or slower private employment would have grown in higher-exposure municipalities relative to lower-exposure municipalities without the escalation.

| Assumed relative growth without escalation | Estimated differential change | Conditional 95% confidence interval |
| ---: | ---: | ---: |
| −5.00% | +4.10% | −1.23% to +9.71% |
| 0.00% | −1.11% | −6.17% to +4.23% |
| +2.00% | −3.05% | −8.01% to +2.18% |
| +5.00% | −5.82% | −10.64% to −0.74% |

At **0%**, the dashboard reproduces the baseline model. At **+2%**, the estimated loss crosses the proposed 3% threshold, yet the interval still includes zero. Each interval treats the selected assumption as fixed. Table 15C in the notebook compares the dashboard with the notebook calculations across nine scenarios.

## Reproduce the analysis

1. Open the [main analysis notebook in Colab](https://colab.research.google.com/github/LucasDiiorio/Final-Project-Econ5200/blob/main/ECON5200_Puerto_Rico_Debt_Crisis_Analysis__1.ipynb). Use the version ending in `__1.ipynb`. The similarly named notebook without that suffix is an earlier version.
2. Start a fresh runtime and choose **Runtime → Run all**. The notebook looks for `analytical_panel_2005_2016.csv` in `data/` or the working directory, then uses the [2005–2016 data archive](puerto_rico_backup_2005_2016-2.zip). If the automatic download fails, upload that archive to Colab’s Files pane with its original filename and rerun the data cell.
3. Confirm the sample contains 3,696 unique municipality-quarter observations, with 39 higher-exposure and 38 lower-exposure municipalities. The baseline coefficient should round to −0.011131 and its clustered standard error to 0.026377.
4. Compare the exported model parameters with [results.json](results.json). The dashboard loads this file. To use a new export locally, save it beside [app.py](app.py) and restart the app.

The [exploratory notebook](Final_Project_EDA_Polished.ipynb) documents the preliminary analysis. The shorter 2010–2016 archive omits five years required for the full model.

## Run the dashboard locally

The dashboard can run directly from the saved model results. With Git and Python 3 installed, run these commands in a macOS or Linux terminal.

```bash
git clone https://github.com/LucasDiiorio/Final-Project-Econ5200.git
cd Final-Project-Econ5200
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m streamlit run app.py
```

Open the local URL printed in the terminal. Set the slider to 0% and then +2% to check that both the estimate and the interval match the table above. The [requirements file](requirements.txt) covers the dashboard. The full analysis uses additional scientific packages in Colab.

## Adversarial Q&A

[Open a question](https://github.com/LucasDiiorio/Final-Project-Econ5200/issues/new) about the research design, assumptions or recommendation. Please identify the relevant notebook table or dashboard scenario so the response can address the evidence directly.

[View open questions](https://github.com/LucasDiiorio/Final-Project-Econ5200/issues) · [Read closed discussions](https://github.com/LucasDiiorio/Final-Project-Econ5200/issues?q=is%3Aissue%20is%3Aclosed)
