
import streamlit as st
import json
import math
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path
from matplotlib.ticker import PercentFormatter


# ============================================
# 1. Dashboard configuration
# ============================================

st.set_page_config(
    page_title="Puerto Rico | Economic Recovery",
    page_icon="📊",
    layout="wide"
)


# ============================================
# 2. Load validated regression results
# ============================================

with open(Path(__file__).with_name("results.json"), "r") as file:
    results = json.load(file)


# ============================================
# 3. Dashboard introduction
# ============================================

st.caption("ECON 5200 | CONSULTING PROJECT | 2005–2016")

st.title("Puerto Rico's Debt Crisis and Private Employment")

st.subheader(
    "Should DDEC prioritize municipalities with greater "
    "government employment dependence?"
)

st.write(
    "This dashboard examines whether the 2014 escalation of "
    "Puerto Rico's debt crisis disproportionately affected "
    "private employment in municipalities with greater "
    "dependence on government employment."
)

st.divider()


# ============================================
# 4. Interactive counterfactual scenario
# ============================================

st.header("1. Explore a counterfactual scenario")

st.write(
    "How differently would private employment have grown "
    "in higher-exposure municipalities without the crisis?"
)

assumed_gap = st.slider(
    "Assumed relative employment growth without the crisis (%)",
    min_value=-5.0,
    max_value=5.0,
    value=0.0,
    step=0.25
)

st.caption(
    "Zero assumes parallel trends. Negative values assume "
    "weaker underlying growth in higher-exposure municipalities. "
    "Positive values assume stronger underlying growth."
)


# ============================================
# 5. Calculate counterfactual and uncertainty
# ============================================

# Adjust the baseline regression coefficient
adjusted_estimate = (
    results["estimate"]
    - math.log1p(assumed_gap / 100)
)

# Calculate the confidence interval margin
margin = results["critical"] * results["se"]

# Convert log coefficients into percentage effects
effect = 100 * math.expm1(adjusted_estimate)

lower_ci = 100 * math.expm1(
    adjusted_estimate - margin
)

upper_ci = 100 * math.expm1(
    adjusted_estimate + margin
)

# Retrieve the predetermined policy threshold
threshold = results["threshold_pct"]


# ============================================
# 6. Display scenario results
# ============================================

st.header("2. Estimated employment outcomes")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Estimated employment effect",
    f"{effect:+.2f}%"
)

col2.metric(
    "Conditional 95% confidence interval",
    f"{lower_ci:+.2f}% to {upper_ci:+.2f}%"
)

col3.metric(
    "Policy intervention threshold",
    f"{threshold:.2f}%"
)


# ============================================
# 6a. Interactive counterfactual visualization
# ============================================

st.divider()

st.subheader("Sensitivity of the Estimated Employment Effect")

st.write(
    "Explore how alternative assumptions about underlying "
    "employment growth affect the estimated impact of the "
    "debt crisis."
)

# Generate counterfactual growth assumptions
scenario_grid = np.linspace(-5, 5, 201)

# Calculate adjusted log estimates
scenario_estimates = (
    results["estimate"]
    - np.log1p(scenario_grid / 100)
)

# Calculate employment effects
scenario_effect = 100 * np.expm1(
    scenario_estimates
)

# Calculate lower confidence bounds
scenario_lower = 100 * np.expm1(
    scenario_estimates - margin
)

# Calculate upper confidence bounds
scenario_upper = 100 * np.expm1(
    scenario_estimates + margin
)

# Define dashboard colors
navy = "#17365D"
blue = "#2869A6"
light_blue = "#B8D4ED"
red = "#B84942"
gray = "#667085"

# Create visualization
fig, ax = plt.subplots(figsize=(12, 6.5))

fig.patch.set_facecolor("white")
ax.set_facecolor("white")

# Plot conditional confidence interval
ax.fill_between(
    scenario_grid,
    scenario_lower,
    scenario_upper,
    color=light_blue,
    alpha=0.45,
    label="Conditional 95% confidence interval"
)

# Plot estimated employment effect
ax.plot(
    scenario_grid,
    scenario_effect,
    color=navy,
    linewidth=3,
    label="Estimated employment effect"
)

# Add zero-effect reference line
ax.axhline(
    0,
    color=gray,
    linestyle="--",
    linewidth=1.4,
    label="Zero effect"
)

# Add policy intervention threshold
ax.axhline(
    threshold,
    color=red,
    linestyle="--",
    linewidth=2,
    label=f"Policy threshold ({threshold:.0f}%)"
)

# Connect visualization to the Streamlit slider
ax.axvline(
    assumed_gap,
    color=blue,
    linestyle=":",
    linewidth=1.8
)

# Highlight the selected employment estimate
ax.scatter(
    assumed_gap,
    effect,
    color=navy,
    edgecolor="white",
    linewidth=2,
    s=160,
    zorder=5
)

# Dynamically position the annotation
if assumed_gap >= 0:

    annotation_x = -25
    horizontal_alignment = "right"

else:

    annotation_x = 25
    horizontal_alignment = "left"

# Display selected counterfactual scenario
ax.annotate(
    f"Assumption: {assumed_gap:+.2f}%\n"
    f"Effect: {effect:+.2f}%\n"
    f"95% CI: [{lower_ci:+.2f}%, {upper_ci:+.2f}%]",
    xy=(assumed_gap, effect),
    xytext=(annotation_x, 45),
    textcoords="offset points",
    ha=horizontal_alignment,
    fontsize=10,
    color=navy,
    bbox=dict(
        boxstyle="round,pad=0.6",
        facecolor="white",
        edgecolor=blue,
        alpha=0.95
    ),
    arrowprops=dict(
        arrowstyle="->",
        color=blue
    )
)

# Format axis limits
ax.set_xlim(-5.2, 5.2)
ax.set_ylim(-12, 12)

# Format axis intervals
ax.set_xticks(np.arange(-5, 6, 1))
ax.set_yticks(np.arange(-12, 13, 3))

# Display axis values as percentages
ax.xaxis.set_major_formatter(PercentFormatter(100))
ax.yaxis.set_major_formatter(PercentFormatter(100))

# Add axis labels
ax.set_xlabel(
    "Assumed Relative Employment Growth Without the Crisis",
    fontsize=11,
    labelpad=12
)

ax.set_ylabel(
    "Estimated Differential Employment Effect",
    fontsize=11,
    labelpad=12
)

# Improve visual presentation
ax.grid(axis="y", alpha=0.18)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

ax.spines["left"].set_color("#D0D5DD")
ax.spines["bottom"].set_color("#D0D5DD")

# Add legend
ax.legend(
    loc="lower left",
    frameon=False,
    fontsize=10
)

fig.tight_layout()

# Render the interactive visualization
st.pyplot(fig, width="stretch")

# Close figure to prevent unnecessary memory usage
plt.close(fig)

# Explain visualization
st.caption(
    "The shaded region represents the conditional 95% confidence "
    "interval. The blue marker identifies the selected scenario. "
    "The red dashed line represents the proposed policy threshold."
)

st.divider()


# ============================================
# 7. Policy decision
# ============================================

st.header("3. Policy implications")

# Evaluate whether the estimated effect reaches the threshold
if effect <= threshold:

    st.warning(
        "The estimated employment loss reaches the proposed "
        "policy intervention threshold. Additional evidence "
        "of causal attribution is required before intervention."
    )

else:

    st.info(
        "The estimated employment loss does not reach the "
        "proposed policy intervention threshold."
    )

# Evaluate uncertainty surrounding the policy threshold
if lower_ci <= threshold <= upper_ci:

    st.warning(
        "The confidence interval includes the policy threshold. "
        "An economically meaningful employment loss remains possible."
    )

elif upper_ci < threshold:

    st.warning(
        "The entire confidence interval exceeds the proposed "
        "employment loss threshold in magnitude."
    )

else:

    st.info(
        "The confidence interval excludes an employment loss "
        "as large as the proposed intervention threshold."
    )


# ============================================
# 8. Identification limitations
# ============================================

st.header("4. Identification and limitations")

st.write(
    "The baseline analysis uses a difference-in-differences "
    "model with municipality and calendar-quarter fixed effects, "
    "with standard errors clustered by municipality."
)

st.write(
    f"Observations: {results['n']:,}"
)

st.write(
    f"Municipalities: {results['municipalities']}"
)

st.write(
    f"Quarterly pre-trend p-value: "
    f"{results['pretrend_p']:.4f}"
)

st.warning(
    "The original quarterly pre-trend test rejects the joint "
    "null hypothesis. This limits causal interpretation. "
    "Scenario intervals treat the selected assumption as fixed."
)


# ============================================
# 9. Recommendation
# ============================================

st.header("5. Recommendation")

st.write(
    "DDEC should consider observed employment losses, "
    "the proportional severity of local contractions and "
    "evidence of local economic distress before prioritizing "
    "municipalities for recovery assistance."
)

st.write(
    "Government employment dependence alone provides "
    "insufficient evidence for determining municipal "
    "recovery priorities."
)

st.divider()


# ============================================
# 10. Data source and attribution
# ============================================

st.caption(
    "Source: U.S. Bureau of Labor Statistics | "
    "Quarterly Census of Employment and Wages | 2005–2016"
)

st.caption(
    "Lucas Diiorio | ECON 5200 | Final Consulting Project"
)
