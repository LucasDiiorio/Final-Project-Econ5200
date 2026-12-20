"""Puerto Rico private employment, ECON 5200. Importable analysis and CLI.

From the project root, run python src/analysis.py --help for data options.
The main notebook also imports robustness_value, sensitivity and export_results.
No model runs, network calls or file writes occur on import.
"""
from __future__ import annotations

import argparse
from io import BytesIO
import json
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.stats import t
import statsmodels.formula.api as smf

PANEL = "analytical_panel_2005_2016.csv"
ARCHIVE = "puerto_rico_backup_2005_2016-2.zip"
URL = "https://raw.githubusercontent.com/LucasDiiorio/Final-Project-Econ5200/main/" + ARCHIVE
FE = "C(area_fips) + C(period)"
GAPS = (-5, -3, -2, -1, 0, 1, 2, 3, 5)


def load_panel(source=None, *, download=False):
    """Read the project's CSV or a ZIP containing it, without extracting files."""
    if source is None:
        roots = [Path.cwd(), Path(__file__).resolve().parent.parent]
        candidates = [root / folder / name for root in roots
                      for name in (PANEL, ARCHIVE) for folder in ("data", ".")]
        source = next((p for p in candidates if p.is_file()), None)
    if source is None:
        if not download:
            raise FileNotFoundError(f"Supply {PANEL} or {ARCHIVE}, or enable download.")
        with urlopen(URL, timeout=90) as response:
            source = BytesIO(response.read())
    else:
        source = Path(source)
    if isinstance(source, BytesIO) or source.suffix.lower() == ".zip":
        with ZipFile(source) as z:
            names = [s for s in z.namelist() if Path(s).name == PANEL
                     and "__MACOSX" not in s]
            if len(names) != 1:
                raise ValueError(f"Expected exactly one {PANEL} in the archive.")
            source = BytesIO(z.read(names[0]))
    return prepare_panel(pd.read_csv(source, dtype={"area_fips": str}))


def classify_exposure(panel):
    """Return one unrounded 2010–2012 mean share and assignment per municipality."""
    base = panel.loc[panel.year.between(2010, 2012)]
    groups = base.groupby("area_fips")["government_share"]
    if (not groups.count().eq(12).all()
            or base.area_fips.nunique() != panel.area_fips.nunique()):
        raise ValueError("Every municipality needs all 12 baseline quarters.")
    shares = groups.mean().rename("baseline_gov_share")
    return shares.to_frame().assign(treated=shares.ge(shares.median()).astype(int))


def prepare_panel(raw):
    """Validate the balanced study panel and recompute all regression inputs.

    Government jobs here are territorial plus municipal jobs. The total less
    private and federal jobs avoids relying on suppressed component series.
    Stored derived columns, if supplied, must agree with the recomputation.
    """
    keys = ["area_fips", "year", "qtr"]
    jobs = ["total_employment", "private_employment", "federal_employment"]
    d = raw.copy()
    missing = set(keys + jobs).difference(d.columns)
    if missing:
        raise ValueError(f"Missing panel columns: {sorted(missing)}")
    d["area_fips"] = d.area_fips.astype(str).str.strip()
    if (not d.area_fips.str.fullmatch(r"72\d{3}").all()
            or "72049" in set(d.area_fips) or d.area_fips.nunique() != 77):
        raise ValueError("Expected 77 Puerto Rico municipalities excluding Culebra.")
    for col in keys[1:] + jobs:
        d[col] = pd.to_numeric(d[col], errors="raise")
    if not np.isfinite(d[keys[1:] + jobs].to_numpy(dtype=float)).all():
        raise ValueError("Nonfinite employment counts or calendar keys.")
    if (len(d) != 3696 or d.duplicated(keys).any()
            or not d.year.isin(range(2005, 2017)).all()
            or not d.qtr.isin([1, 2, 3, 4]).all()):
        raise ValueError("Expected 48 unique quarters per municipality in 2005–2016.")
    d = d.astype({"year": int, "qtr": int}).sort_values(keys).reset_index(drop=True)
    gov = d.total_employment - d.private_employment - d.federal_employment
    if (d.private_employment.le(0).any() or d.federal_employment.lt(0).any()
            or gov.lt(-1e-8).any()):
        raise ValueError("Invalid employment levels or government residual.")

    def put(name, values):
        if name in d and not np.allclose(d[name], values, rtol=1e-8, atol=1e-9):
            raise ValueError(f"Stored {name} disagrees with the panel inputs.")
        d[name] = values

    put("government_employment", gov)
    put("government_share", gov / d.total_employment)
    exposure = classify_exposure(d)
    if exposure.treated.sum() != 39:
        raise ValueError("Expected 39 higher- and 38 lower-exposure municipalities.")
    for col in exposure:
        put(col, d.area_fips.map(exposure[col]))
    put("post", d.year.ge(2014).astype(int))
    put("did", d.treated * d.post)
    put("log_private_employment", np.log(d.private_employment))
    d["period"] = d.year.astype(str) + "Q" + d.qtr.astype(str)
    d["rel_time"] = 4 * (d.year - 2014) + d.qtr - 1
    return d


def _fit(d, terms):
    """OLS with municipality and calendar-quarter effects and clustered inference."""
    if d.treated.nunique() != 2 or d.post.nunique() != 2:
        raise ValueError("Both exposure groups and both periods are required.")
    return smf.ols(f"log_private_employment ~ {terms} + {FE}", d, missing="raise").fit(
        cov_type="cluster", use_t=True,
        cov_kwds={"groups": d.area_fips, "use_correction": True, "df_correction": True})


def fit_did(panel):
    """Estimate the high-minus-low change in log jobs, post minus pre."""
    return _fit(panel, "did")


def fit_event_study(panel):
    """Return the fitted event study and quarterly log gaps relative to 2013 Q4."""
    if -1 not in set(panel.rel_time):
        raise ValueError("2013 Q4 must be present as the reference quarter.")
    times = sorted(set(panel.rel_time) - {-1})
    names = [f"lead_{-k}" if k < 0 else f"lag_{k}" for k in times]
    d = panel.assign(**{name: panel.treated * panel.rel_time.eq(k)
                        for k, name in zip(times, names)})
    fit = _fit(d, " + ".join(names))
    ci = fit.conf_int().loc[names]
    table = pd.DataFrame({
        "quarter": [str(pd.Period("2014Q1", freq="Q") + int(k)) for k in times],
        "rel_time": times,
        "coefficient": fit.params.loc[names].to_numpy(),
        "se": fit.bse.loc[names].to_numpy(),
        "ci_lower": ci.iloc[:, 0].to_numpy(),
        "ci_upper": ci.iloc[:, 1].to_numpy(),
        "p_value": fit.pvalues.loc[names].to_numpy(),
    })
    return fit, table


def joint_pretrend_test(event_model):
    """Test all pre-period interactions jointly with the clustered F reference."""
    leads = [name for name in event_model.params.index if name.startswith("lead_")]
    if not leads:
        raise ValueError("The event study must include pre-reference quarters.")
    test = event_model.f_test(", ".join(f"{name} = 0" for name in leads))
    if int(test.df_num) != len(leads):
        raise ValueError("The restrictions lack full covariance rank.")
    return {"restrictions": len(leads), "df_denom": int(test.df_denom),
            "wald": float(test.fvalue) * len(leads), "F": float(test.fvalue),
            "p_value": float(test.pvalue)}


def robustness_value(t_stat, dof):
    """Equal partial R-squared needed to erase a point estimate, classical OLS."""
    if dof <= 0 or not np.isfinite([dof, t_stat]).all():
        raise ValueError("Finite inputs and positive residual degrees of freedom required.")
    f = abs(t_stat) / np.sqrt(dof)
    return float(2 * f / (np.hypot(f, 2) + f))


def sensitivity(d):
    """Match Table 15 using size_k, goods and trade, each interacted with post."""
    time = "time" if "time" in d else "period"
    fixed = f"C(area_fips) + C({time})"
    y = "log_private_employment ~ did + " + fixed
    x = "did ~ " + fixed
    base_y = smf.ols(y, d, missing="raise").fit()
    base_x = smf.ols(x, d, missing="raise").fit()
    rows = {}
    for key in ("size_k", "goods", "trade"):
        data = d.assign(z=d[key] * d.post)
        full_y = smf.ols(y + " + z", data, missing="raise").fit()
        full_x = smf.ols(x + " + z", data, missing="raise").fit()
        rows[key] = {"Treatment partial R² (%)": 100 * (1 - full_x.ssr / base_x.ssr),
                     "Outcome partial R² (%)": 100 * (1 - full_y.ssr / base_y.ssr),
                     "Absolute shift": abs(full_y.params["did"] - base_y.params["did"])}
    rv = robustness_value(base_y.tvalues["did"], base_y.df_resid)
    return rv, pd.DataFrame(rows).T.sort_values("Absolute shift", ascending=False)


def export_results(d, row, rv, path="results.json"):
    """Preserve the notebook's dashboard schema. Pass path=None for a dry run."""
    count = int(d.area_fips.nunique())
    if int(row["N"]) != len(d):
        raise ValueError("Regression and export samples differ.")
    result = {
        "question": "Should DDEC prioritize municipalities by government employment share?",
        "design": "Difference-in-differences",
        "estimand": "High minus low exposure, post minus pre",
        "estimate": float(row["b"]), "se": float(row["SE"]), "unit": "log private jobs",
        "n": len(d), "municipalities": count, "critical": float(t.ppf(.975, count - 1)),
        "baseline": float(d.loc[(d.post == 0) & (d.treated == 0), "private_employment"].mean()),
        "threshold_pct": -3.0, "pretrend_p": float(row["Pre p"]), "robustness_value": float(rv),
    }
    content = json.dumps(result, indent=2, allow_nan=False)
    if path is not None:
        Path(path).write_text(content + "\n", encoding="utf-8")
    return result


def counterfactual(results, gap_pct):
    """Apply a fixed, multiplicative no-crisis growth gap to both CI limits."""
    if not np.isfinite(gap_pct) or gap_pct <= -100:
        raise ValueError("The growth gap must be finite and greater than -100%.")
    center = results["estimate"] - np.log1p(gap_pct / 100)
    margin = results["critical"] * results["se"]
    lo, effect, hi = 100 * np.expm1([center - margin, center, center + margin])
    threshold = results["threshold_pct"]
    return {"gap_pct": gap_pct, "effect_pct": float(effect), "lower_pct": float(lo),
            "upper_pct": float(hi), "threshold_pct": threshold,
            "reaches_threshold": bool(effect <= threshold),
            "interval_includes_threshold": bool(lo <= threshold <= hi)}


def run_analysis(panel, output_dir="analysis_output"):
    """Write separate replication products. Leave the live dashboard inputs alone."""
    fit = fit_did(panel)
    events, table = fit_event_study(panel)
    test = joint_pretrend_test(events)
    # The point-estimate sensitivity bound uses the classical, not clustered, t ratio.
    ols = smf.ols("log_private_employment ~ did + " + FE, panel, missing="raise").fit()
    rv = robustness_value(ols.tvalues["did"], ols.df_resid)
    row = {"b": fit.params["did"], "SE": fit.bse["did"], "N": int(fit.nobs),
           "Pre p": test["p_value"]}
    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)
    results = export_results(panel, row, rv, folder / "results.json")
    scenarios = pd.DataFrame([counterfactual(results, g) for g in GAPS])
    table.to_csv(folder / "event_study_results.csv", index=False)
    scenarios.to_csv(folder / "scenarios.csv", index=False)
    pd.DataFrame([test]).to_csv(folder / "joint_pretrend_test.csv", index=False)
    return results, test, table, scenarios


def main():
    parser = argparse.ArgumentParser(description="Reproduce the ECON 5200 Puerto Rico analysis.")
    parser.add_argument("--data", type=Path, help="Panel CSV or the project data archive")
    parser.add_argument("--download", action="store_true", help="Use GitHub if no local data exist")
    parser.add_argument("--output", type=Path, default=Path("analysis_output"))
    args = parser.parse_args()
    panel = load_panel(args.data, download=args.download)
    results, test, _, scenarios = run_analysis(panel, args.output)
    print(json.dumps(results, indent=2))
    print(f"Joint pre-trend F({test['restrictions']}, {test['df_denom']}) = "
          f"{test['F']:.6f}, p = {test['p_value']:.6f}")
    print(scenarios.round(2).to_string(index=False))
    print(f"Replication files saved in {args.output.resolve()}")


if __name__ == "__main__":
    main()
