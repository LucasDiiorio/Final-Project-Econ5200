[README(2).md](https://github.com/user-attachments/files/36599408/README.2.md)
# Final-Project-Econ5200# Puerto Rico’s debt crisis and private employment

Lucas Diiorio · ECON 5200 · Final consulting project

[Interactive dashboard](https://final-project-econ5200-tpgoeptrdqpytktlkifl5k.streamlit.app/) · [Open the analysis in Colab](https://colab.research.google.com/github/LucasDiiorio/Final-Project-Econ5200/blob/main/ECON5200_Puerto_Rico_Debt_Crisis_Analysis__1.ipynb) · [Peer questions and responses](https://github.com/LucasDiiorio/Final-Project-Econ5200/issues)

<!-- Add the five-minute presentation link above before submission. -->

## Should government employment dependence determine recovery priorities?

**Recommendation.** Puerto Rico’s Department of Economic Development and Commerce (DDEC) should consider both the number of private jobs lost and the percentage decline in each municipality. Government employment dependence alone provides too little evidence to assign priority.

The estimated change in private employment after the 2014 escalation was **1.11% lower** in higher-exposure municipalities relative to lower-exposure municipalities. The **95% confidence interval spans −6.17% to +4.23%**. It includes both zero and the proposed 3% additional loss that would justify priority review. The data leave open the possibility of a loss large enough to matter.

## Explore the decision

The dashboard slider sets the assumed difference in underlying employment growth between the groups without the crisis escalation. Start at zero to reproduce the baseline. Move to +2% to see how the recommendation depends on the comparison between municipalities.

| Assumed relative growth without the escalation | Estimated differential change | Conditional 95% interval |
| ---: | ---: | ---: |
| −5.00% | +4.10% | −1.23% to +9.71% |
| 0.00% | −1.11% | −6.17% to +4.23% |
| +2.00% | −3.05% | −8.01% to +2.18% |

At +2%, the point estimate crosses the −3% threshold. The interval still includes zero. Each interval holds the selected growth assumption fixed, so it omits uncertainty about which assumption is appropriate.

## Data and identification

The [BLS Quarterly Census of Employment and Wages](https://www.bls.gov/cew/downloadable-data-files.htm) measures jobs at establishments. The panel covers 77 municipalities for 48 quarters from 2005 Q1 through 2016 Q4, yielding 3,696 observations. Culebra is excluded because some private employment counts were suppressed.

- **Outcome.** The natural log of the average monthly number of covered private jobs in each quarter.
- **Exposure.** Subtract private and federal jobs from total covered jobs to measure combined territorial and municipal employment. Average its share of total jobs over 2010–2012. The 39 municipalities at or above the unrounded median form the higher-exposure group. The other 38 form the comparison group.
- **Design.** Difference-in-differences compares changes in the two groups from 2005–2013 to 2014–2016. The model includes municipality and calendar-quarter fixed effects and clusters standard errors by municipality. Both groups experienced the crisis, so this comparison cannot measure the island-wide effect.

A causal interpretation requires the groups to have followed parallel trends in log private employment without the escalation. The quarterly joint pre-trend test rejects equality of the pre-period coefficients to zero (F = 1.7288, p = 0.0241). If higher-exposure municipalities were already declining faster, the model could overstate the additional loss attributable to the crisis. Starting the analysis in 2010 gives an estimate of −0.74% and a pre-trend p-value of 0.3186. The shorter window provides fewer quarters to detect differences and cannot establish parallel trends.

## Reproduce the analysis in Colab

1. Open the [December 19 analysis notebook](ECON5200_Puerto_Rico_Debt_Crisis_Analysis__1.ipynb) using the Colab link above. The filename ends in `__1.ipynb`. The similarly named file without that suffix is an earlier version.
2. Start a fresh runtime and run the cells in order. The notebook reads `analytical_panel_2005_2016.csv` from `data/` or the working directory. If neither copy exists, it reads the [2005–2016 archive](puerto_rico_backup_2005_2016-2.zip) from the working directory or GitHub. If the download fails, upload that archive to the Colab working directory with its filename unchanged and rerun the data cell.
3. Confirm 3,696 unique municipality-quarter records and the 39/38 group split. The baseline log coefficient should round to −0.011131 and the municipality-clustered standard error to 0.026377.
4. Compare the exported model inputs with [results.json](results.json). The dashboard reads this file each time it runs. A new export in Colab must be copied next to `app.py` to update the local app.

The [exploratory notebook](Final_Project_EDA_Polished.ipynb) documents the earlier data preparation. The shorter 2010–2016 archive cannot reproduce the full baseline.

## Run the dashboard locally

With Python 3 and Git installed, run these commands in a macOS or Linux terminal.

```bash
git clone https://github.com/LucasDiiorio/Final-Project-Econ5200.git
cd Final-Project-Econ5200
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m streamlit run app.py
```

Open the local URL printed in the terminal. Check the slider against the three scenarios above. The [dashboard requirements](requirements.txt) cover the app. The analysis notebook uses additional scientific Python packages available in Colab.
