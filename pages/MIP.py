import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.mip_data import list_templates, load_template, get_assumption
from src.mip_engine import (
    monthly_payroll, break_even_units, startup_capital,
    capacity_check, five_year_projection, monthly_profit,
)

st.title("MIP: Business Planner")
st.page_link("app.py", label="Back to MEAS: Solano overview")

# ---------- choose pre-built or custom ----------
MIN_WAGE = get_assumption("min_wage")
mode = st.sidebar.radio("Start from", ["Pre-built business", "Custom business"])

if mode == "Pre-built business":
    templates = list_templates()
    industry = st.sidebar.selectbox("Industry", templates["industry"].unique())
    in_industry = templates[templates["industry"] == industry]
    business = st.sidebar.selectbox("Business", in_industry["business_type"])
    template_id = in_industry[in_industry["business_type"] == business]["template_id"].iloc[0]
    case = st.sidebar.radio("Scenario", ["low", "base", "high"], index=1)
    t = load_template(template_id, case)
else:
    template_id, case = "custom", "base"
    business = st.sidebar.text_input("Business name", "My business")
    unit = st.sidebar.text_input("What is one unit you sell?", "sale")
    n_roles = st.sidebar.number_input("Number of staff roles", 0, 5, 0)
    burden = st.sidebar.number_input("Payroll burden rate", 0.0, 0.5, 0.10,
        help="Employer taxes plus workers' comp, as a share of wages.")
    custom_roles = [{"name": f"Role {i+1}", "hourly_wage": MIN_WAGE, "hours_per_week": 20.0,
                     "headcount": 1, "burden_rate": burden} for i in range(n_roles)]
    t = {"unit_name": unit, "price_per_unit": 0.0, "variable_cost_per_unit": 0.0,
         "max_units_per_month": 100.0, "buildout_costs": 0.0, "fixed_monthly_other": 0.0,
         "roles": custom_roles, "items": None}

# ---------- editable assumptions  ----------
st.sidebar.header("Edit assumptions")
key = f"{template_id}_{case}"
price = st.sidebar.number_input(f"Price per {t['unit_name']}", value=float(t["price_per_unit"]), min_value=0.0, key=f"{key}_price")
variable_cost = st.sidebar.number_input(f"Variable cost per {t['unit_name']}", value=float(t["variable_cost_per_unit"]), min_value=0.0, key=f"{key}_var")
max_units = st.sidebar.number_input("Max units per month", value=float(t["max_units_per_month"]), min_value=1.0, key=f"{key}_max")
buildout = st.sidebar.number_input("Startup buildout costs ($)", value=float(t["buildout_costs"]), min_value=0.0, key=f"{key}_build")
fixed_other = st.sidebar.number_input("Other fixed monthly costs ($)", value=float(t["fixed_monthly_other"]), min_value=0.0, key=f"{key}_fixed")

# ---------- staff ----------
st.sidebar.header("Edit staff")
roles = []
for i, role in enumerate(t["roles"]):
    rk = f"{key}_role{i}"
    wage = st.sidebar.number_input(f"{role['name']} hourly wage", value=float(role["hourly_wage"]), min_value=0.0, key=f"{rk}_wage")
    hours = st.sidebar.number_input(f"{role['name']} hours per week", value=float(role["hours_per_week"]), min_value=0.0, key=f"{rk}_hours")
    count = st.sidebar.number_input(f"{role['name']} headcount", value=int(role["headcount"]), min_value=0, step=1, key=f"{rk}_count")
    roles.append({**role, "hourly_wage": wage, "hours_per_week": hours, "headcount": count})

try:
    payroll = monthly_payroll(roles, 0.0, MIN_WAGE)
except ValueError as e:
    st.error(str(e))
    st.stop()

fixed_total = fixed_other + payroll

try:
    be_month, be_year = break_even_units(fixed_total, price, variable_cost)
except ValueError:
    st.info("Enter a price above your variable cost in the sidebar to see results.")
    st.stop()


runway_months = st.sidebar.slider("Months of runway", 0, 12, 6, key=f"{key}_runway")
cap = startup_capital(buildout, fixed_total, runway_months)

# ---------- first metric row ----------
st.subheader(f"{business} in Solano County")
col1, col2, col3 = st.columns(3)
col1.metric("Break-even per month", f"{be_month:,.0f} {t['unit_name']}")
col2.metric("Monthly payroll", f"${payroll:,.0f}")
col3.metric("Minimum startup capital", f"${cap['total']:,.0f}")

# ---------- profit and margin ----------
units = st.sidebar.number_input(f"Expected {t['unit_name']}s per month",
    value=float(min(be_month * 1.25, max_units)), min_value=0.0, key=f"{key}_units")
revenue = units * price
profit = monthly_profit(units, price, variable_cost, fixed_total)
margin_pct = profit / revenue if revenue > 0 else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Monthly revenue", f"${revenue:,.0f}")
c2.metric("Monthly profit", f"${profit:,.0f}")
c3.metric("Profit margin", f"{margin_pct:.0%}")
c4.metric("Yearly profit", f"${profit * 12:,.0f}")
st.caption("Profit is after paying every listed role. If the owner fills a role, it's after the owner's pay.")

# ---------- sources (skipped for custom) ----------
if t["items"] is not None:
    counts = t["items"]["status"].value_counts()
    st.caption(f"Inputs: {counts.get('sourced', 0)} sourced, {counts.get('estimate', 0)} estimated, {counts.get('placeholder', 0)} placeholder.")
    with st.expander("Where these numbers come from"):
        st.dataframe(t["items"], hide_index=True)

# ---------- capacity message ----------
check = capacity_check(be_month, max_units)
if not check["feasible"]:
    st.error("Break-even needs more than the team can deliver. Raise capacity, cut costs, or raise price.")
elif check["capacity_utilization"] > 0.8:
    st.warning(f"Break-even uses {check['capacity_utilization']:.0%} of capacity, leaving little room for a slow month.")
else:
    st.success(f"Break-even uses {check['capacity_utilization']:.0%} of capacity.")

# ---------- break-even chart ----------
xs = list(range(0, int(max_units) + 1, max(1, int(max_units // 50))))
fig = go.Figure()
fig.add_scatter(x=xs, y=[price * x for x in xs], name="Revenue")
fig.add_scatter(x=xs, y=[fixed_total + variable_cost * x for x in xs], name="Total costs")
fig.add_vline(x=be_month, line_dash="dash", annotation_text="Break-even")
fig.update_layout(xaxis_title=f"{t['unit_name']}s per month", yaxis_title="Dollars per month")
st.plotly_chart(fig, use_container_width=True)

# ---------- five-year projection ----------
growth = st.sidebar.slider("Yearly sales growth", 0.0, 0.5, 0.10, 0.05, key=f"{key}_growth")
proj = five_year_projection(units, growth, price - variable_cost, fixed_total, max_units)
df = pd.DataFrame(proj).set_index("year")
st.subheader("Five-year profit")

# monthly cash position over 60 months, starting from minus total startup capital
months, cash = [], []
running = -cap["total"]
for row in proj:
    for _ in range(12):
        running += row["profit"] / 12
        months.append(len(months) + 1)
        cash.append(running)

# first month the business has earned back its startup capital
payback = next((m for m, c in zip(months, cash) if c >= 0), None)

fig2 = go.Figure()
fig2.add_scatter(x=months, y=cash, fill="tozeroy", name="Cumulative cash")
fig2.add_hline(y=0, line_dash="dash")
if payback:
    fig2.add_vline(x=payback, annotation_text=f"Payback: month {payback}")
fig2.update_layout(xaxis_title="Month", yaxis_title="Cumulative cash ($)")
st.plotly_chart(fig2, use_container_width=True)

if payback is None:
    st.warning("Not paid back within five years at these assumptions.")
st.caption("Assumes fixed costs stay flat; no inflation or added staff.")

st.caption("Planning estimates only, not financial, legal, or tax advice. Defaults are 2026 figures from the listed sources and are not quotes. Edit any number to match your situation.")