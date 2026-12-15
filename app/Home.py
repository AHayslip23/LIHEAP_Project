import streamlit as st

import utils as u

st.set_page_config(page_title="LIHEAP & Food Assistance", layout="wide")
u.show_logo()

st.title("LIHEAP & Food Assistance Dashboard")
st.write(
    "How does LIHEAP energy-assistance enrollment relate to CalFresh benefits and food bank distribution across "
    "San Diego County zip codes? Use the pages in the left sidebar to explore where assistance is concentrated, how "
    "it changed over time and around policy changes, and what the predictive model expects."
)

panel = u.load_panel()
first, last = u.month_label(panel["Month"].min()), u.month_label(panel["Month"].max())
c1, c2, c3, c4 = st.columns(4)
c1.metric("Zip codes", f"{panel['Zip'].nunique()}")
c1.caption("Across San Diego County")
c2.metric("Months of data", f"{panel['Month'].nunique()}")
c2.caption(f"{first} – {last}")
lih = panel.dropna(subset=["LIHEAP"])["Month"]
c3.metric("Months of LIHEAP data", f"{lih.nunique()}")
c3.caption(f"{u.month_label(lih.min())} – {u.month_label(lih.max())} (zip-level)")
c4.metric("Policy changes tracked", f"{len(u.load_events())}")
c4.caption("LIHEAP, CalFresh and food banks")

st.subheader("Pages")
st.markdown(
    """
| Page | What it answers |
|---|---|
| **Map** | Which zip codes have the most enrollment, benefits or need? |
| **Time Series** | How have the three programs changed month to month? |
| **Policy Timeline** | Which policy changes happened when, and what did they coincide with? |
| **Correlation Explorer** | How closely does LIHEAP enrollment track CalFresh and food bank, and at what lag? |
| **Forecast** | What does the predictive model expect for each zip code, and how accurate is it? |
| **Scenario Analysis** | What if LIHEAP enrollment were X% higher or lower? |
| **Demographics** | How does assistance differ by poverty, unemployment, rent and more? |
| **Policy Impact** | How did each program change in the months before vs after a policy change? |
"""
)

st.subheader("Filters")
st.write("Each page's sidebar has filters for **program type**, **time period**, **policy regime**, **city** and "
         "**zip code**. Your choices carry over when you switch pages. The **2023–25** button sets the period to "
         "January 2023 – August 2025, the months with data for all three programs.")

st.subheader("About the forecast models")
st.info(
    "**Disclaimer:** The Forecast models were built with the following strategies:\n\n"
    "1. A **linear regression** model (robust Huber fit) with **CalFresh dollars** as the target variable. Inputs: "
    "LIHEAP enrollment over the previous three months, last month's CalFresh dollars, and zip-code demographics.\n"
    "2. A **linear regression** model (robust Huber fit) with **food bank pounds** as the target variable. Inputs: "
    "LIHEAP enrollment over the previous three months, last month's food bank pounds, and zip-code demographics.\n"
    "3. The models were evaluated by training on **February 2023 – December 2024** and testing on **January – "
    "August 2025**. The deployed models are refit on every month with data (**February 2023 – August 2025**); "
    "CalFresh and food bank data end in August 2025."
)

st.subheader("Key findings")
st.markdown(
    "- From February 2023 to August 2025, LIHEAP enrollment tracks CalFresh dollars closely (Spearman ρ 0.66–0.69) "
    "and food bank pounds moderately (ρ 0.42–0.43). Part of this reflects zip code size: per household, the links are "
    "weaker (ρ ≈ 0.51 for CalFresh, ≈ 0.34 for food bank). LIHEAP shows **where** food assistance is needed more "
    "than **when** it will rise.\n"
    "- The food bank link is moderate in high-poverty zip codes (ρ = 0.56) and absent in low-poverty ones "
    "(ρ = −0.07). With only about 25–30 zip codes per group, this is the only group difference that reaches "
    "nominal significance. CalFresh correlations are similar in every demographic group (ρ 0.48–0.68).\n"
    "- CalFresh benefits fell about 39% county-wide when Emergency Allotments ended in April 2023.\n"
    "- For month-ahead forecasts, last month's value is the strongest predictor. On the held-out January–August 2025 "
    "months, simply repeating last month's value (1.4% error for CalFresh, 10.4% for food bank) was slightly more "
    "accurate than the deployed models (1.7% and 10.8%), scored on the same zip-months. LIHEAP enrollment adds only a "
    "small signal, mostly about which zip codes need more assistance rather than when.\n"
    "- Adding policy indicators to the forecast models never improved accuracy: it made them worse by 0.4–1.5 points in "
    "five of six comparisons and left the sixth unchanged. For CalFresh, every model with policy indicators was less "
    "accurate in the April and July 2025 policy-change months than the same model without them.")

st.subheader("Data sources")
st.markdown(
    "- **LIHEAP:** validated zip-level enrollment counts, San Diego County, January 2023 – December 2025.\n"
    "- **CalFresh:** monthly benefit dollars by zip code, January 2020 – August 2025.\n"
    "- **Food banks:** monthly pounds distributed by Feeding San Diego and the San Diego Food Bank, January 2018 – "
    "August 2025.\n"
    "- **Demographics:** U.S. Census American Community Survey 5-year estimates by zip code.\n"
    "- **Policy changes:** federal and state LIHEAP, CalFresh and food bank policy events compiled for this project.")
st.caption("A San Diego Data Science Alliance project.")
