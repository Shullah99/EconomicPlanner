import streamlit as st
import pandas as pd
from src.mip_data import list_templates, load_template
from src.mip_engine import (
    monthly_payroll,
    break_even_units,
    startup_capital,
    capacity_check,
    five_year_projection
)

st.title("MIP: Business Planner")
templates = list_templates()


industry = st.selectbox("Industry", templates["industry"].unique())
in_industry = templates[templates["industry"] == industry]

business = st.selectbox("Business", in_industry["business_type"])
template_id = in_industry[in_industry["business_type"] == business]["template_id"].iloc[0]

case = st.sidebar.radio("Scenario", ["low", "base", "high"], index=1)
t = load_template(template_id, case)


st.sidebar.header("Edit assumptions")
key = f"{template_id}_{case}"

price = st.sidebar.number_input(f"Price per {t['unit_name']}", value=float(t["price_per_unit"]), min_value=0.0, key=f"{key}_price")
variable_cost = st.sidebar.number_input(f"Variable cost per {t['unit_name']}", value=float(t["variable_cost_per_unit"]), min_value=0.0, key=f"{key}_var")
max_units = st.sidebar.number_input("Max units per month", value=float(t["max_units_per_month"]), min_value=1.0, key=f"{key}_max")
buildout = st.sidebar.number_input("Startup buildout costs ($)", value=float(t["buildout_costs"]), min_value=0.0, key=f"{key}_build")
fixed_other = st.sidebar.number_input("Other fixed monthly costs ($)", value=float(t["fixed_monthly_other"]), min_value=0.0, key=f"{key}_fixed")


payroll = monthly_payroll(t["roles"], 0.0, 16.90)
fixed_total = fixed_other + payroll

try:
    be_month, be_year = break_even_units(fixed_total, price, variable_cost)
except ValueError as e:
    st.error(str(e))
    st.stop()

cap = startup_capital(buildout, fixed_total, 6)

st.subheader(f"{business} in Solano County")
col1, col2, col3 = st.columns(3)
col1.metric("Break-even per month", f"{be_month:,.0f} {t['unit_name']}")
col2.metric("Monthly payroll", f"${payroll:,.0f}")
col3.metric("Minimum startup capital", f"${cap['total']:,.0f}")

counts = t["items"]["status"].value_counts()
st.caption(
    f"Inputs: {counts.get('sourced', 0)} sourced, "
    f"{counts.get('estimate', 0)} estimated, "
    f"{counts.get('placeholder', 0)} placeholder."
)

with st.expander("Where these numbers come from"):
    st.dataframe(t["items"], hide_index=True)


check = capacity_check(be_month, max_units)
if not check["feasible"]:
    st.error("Break-even needs more than the team can deliver. Raise capacity, cut costs, or raise price.")
elif check["capacity_utilization"] > 0.8:
    st.warning(f"Break-even uses {check['capacity_utilization']:.0%} of capacity, leaving little room for a slow month.")
else:
    st.success(f"Break-even uses {check['capacity_utilization']:.0%} of capacity.")

year1_units = st.sidebar.number_input("Expected units per month (year 1)", value=float(min(be_month * 1.25, max_units)), min_value=1.0, key=f"{key}_y1")
growth = st.sidebar.slider("Yearly sales growth", 0.0, 0.5, 0.10, 0.05, key=f"{key}_growth")

margin = price - variable_cost
proj = five_year_projection(year1_units, growth, margin, fixed_total, max_units)
df = pd.DataFrame(proj).set_index("year")
st.subheader("Five-year profit")
st.bar_chart(df["profit"])
st.caption("Assumes fixed costs stay flat; no inflation or added staff.")

st.caption(
    "Planning estimates only, not financial, legal, or tax advice. "
    "Defaults are 2026 figures from the sources listed above and are not quotes. "
    "Edit any number to match your situation."
)