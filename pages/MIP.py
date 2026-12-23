import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.mip_data import list_templates, load_template, get_assumption
from src.mip_engine import (
    monthly_payroll, break_even_units, startup_capital, capacity_check,
    five_year_projection, monthly_profit, payback_months,
    owner_hourly_earnings, cost_per_added_hire,  
)

st.title("MIP: Business Planner")
st.page_link("app.py", label="Back to MEAS: Solano overview")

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
    # CHANGED: no global burden box; each role has its own burden box below
    custom_roles = [{"name": f"Role {i+1}", "hourly_wage": MIN_WAGE, "hours_per_week": 20.0,
                     "headcount": 1, "burden_rate": 0.10} for i in range(n_roles)]
    t = {"unit_name": unit, "price_per_unit": 0.0, "variable_cost_per_unit": 0.0,
         "max_units_per_month": 100.0, "buildout_costs": 0.0, "fixed_monthly_other": 0.0,
         "roles": custom_roles, "items": None}

key = f"{template_id}_{case}"



# ---------- assumptions  ----------
st.sidebar.header("Edit assumptions")
price = st.sidebar.number_input(f"Price per {t['unit_name']}", value=float(t["price_per_unit"]), min_value=0.0, key=f"{key}_price",
    help="What a customer pays for one unit.")
variable_cost = st.sidebar.number_input(f"Variable cost per {t['unit_name']}", value=float(t["variable_cost_per_unit"]), min_value=0.0, key=f"{key}_var",
    help="Cost that rises with each sale, such as supplies or fuel. Not rent or payroll.")
max_units = st.sidebar.number_input("Max units per month", value=float(t["max_units_per_month"]), min_value=1.0, key=f"{key}_max",
    help="Most units your staff can deliver in a month at the starting staffing shown. It scales up or down if you change staff hours below.")
buildout = st.sidebar.number_input("Startup buildout costs ($)", value=float(t["buildout_costs"]), min_value=0.0, key=f"{key}_build",
    help="One-time costs before opening: equipment, a vehicle, permits, deposits.")
fixed_other = st.sidebar.number_input("Other fixed monthly costs ($)", value=float(t["fixed_monthly_other"]), min_value=0.0, key=f"{key}_fixed",
    help="Monthly costs that don't change with sales, such as insurance and software. Payroll is added separately.")
runway_months = st.sidebar.slider("Months of runway", 0, 12, 6, key=f"{key}_runway",
    help="Months of operating costs you hold in cash before sales cover them. Part of startup capital.")



# ---------- staff ----------
st.sidebar.header("Edit staff")
roles = []
for i, role in enumerate(t["roles"]):
    rk = f"{key}_role{i}"
    wage = st.sidebar.number_input(f"{role['name']} hourly wage", value=float(role["hourly_wage"]), min_value=0.0, key=f"{rk}_wage")
    hours = st.sidebar.number_input(f"{role['name']} hours per week", value=float(role["hours_per_week"]), min_value=0.0, key=f"{rk}_hours")
    count = st.sidebar.number_input(f"{role['name']} headcount", value=int(role["headcount"]), min_value=0, step=1, key=f"{rk}_count")
    burden = st.sidebar.number_input(f"{role['name']} burden rate", value=float(role.get("burden_rate", 0.0)),
        min_value=0.0, max_value=0.5, step=0.005, format="%.3f", key=f"{rk}_burden",
        help="Extra employer cost on top of wages (payroll taxes plus workers' comp) as a share of wages. 0.10 means 10%.")   # NEW
    roles.append({**role, "hourly_wage": wage, "hours_per_week": hours, "headcount": count, "burden_rate": burden})

hire_one_time = st.sidebar.number_input("One-time cost of one added hire ($)", value=0.0, min_value=0.0, key=f"{key}_hireone",
    help="Tools, a vehicle, or training for one more employee. A second delivery driver may need a second van.")   # NEW

try:
    payroll = monthly_payroll(roles, 0.0, MIN_WAGE)
except ValueError as e:
    st.error(str(e))
    st.stop()



# ---------- NEW (item 1): capacity scales with staff hours ----------
base_hours = sum(r["hours_per_week"] * r["headcount"] for r in t["roles"])
cur_hours = sum(r["hours_per_week"] * r["headcount"] for r in roles)
if mode == "Pre-built business" and base_hours > 0:
    capacity = max_units * cur_hours / base_hours
else:
    capacity = max_units
if capacity <= 0:
    st.warning("No staff hours are entered, so nothing can be produced. Add hours or headcount in the sidebar.")
    st.stop()

fixed_total = fixed_other + payroll

try:
    be_month, be_year = break_even_units(fixed_total, price, variable_cost)
except ValueError:
    st.info("Enter a price above your variable cost in the sidebar to see results.")
    st.stop()

cap = startup_capital(buildout, fixed_total, runway_months)



# ---------- row 1 ----------
st.subheader(f"{business} in Solano County")
col1, col2, col3 = st.columns(3)
col1.metric("Break-even per month", f"{be_month:,.0f} {t['unit_name']}",
    help="Sales needed each month to cover all costs: fixed costs divided by what is left from each sale after its direct costs.")
col2.metric("Monthly payroll", f"${payroll:,.0f}", help="Wages plus employer taxes and insurance for every role.")
col3.metric("Minimum startup capital", f"${cap['total']:,.0f}",
    help="One-time buildout plus the months of runway you chose, assuming no sales during runway.")



# ---------- row 2: profit ----------
units = st.sidebar.number_input(f"Expected {t['unit_name']}s per month", value=float(min(be_month * 1.25, capacity)), min_value=0.0, key=f"{key}_units",
    help="Your best guess of monthly sales. Profit and the chart use this number.")
revenue = units * price
profit = monthly_profit(units, price, variable_cost, fixed_total)
margin_pct = profit / revenue if revenue > 0 else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Monthly revenue", f"${revenue:,.0f}")
c2.metric("Monthly profit", f"${profit:,.0f}", help="Revenue minus all costs, after paying every listed role.")
c3.metric("Profit margin", f"{margin_pct:.0%}", help="Monthly profit as a share of revenue.")
c4.metric("Yearly profit", f"${profit * 12:,.0f}")



# ---------- payback, owner earnings, hire cost ----------
owner_hours = st.sidebar.number_input("Your hours per week in the business", value=40.0, min_value=1.0, key=f"{key}_ownerhrs",
    help="Used to work out profit per owner hour.")
try:
    payback_text = f"{payback_months(cap['total'], profit):.0f} months"
except ValueError:
    payback_text = "Not at this sales level"
per_hour = owner_hourly_earnings(profit, owner_hours)

d1, d2, d3 = st.columns(3)
d1.metric("Payback time", payback_text, help="Months of profit needed to earn back your startup capital, at the expected sales level.")
d2.metric("Profit per owner hour", f"${per_hour:,.2f}",
    help="Profit left after all listed roles are paid, divided by your hours. If you fill one of the listed roles, add your own wage to this figure.")
if roles:
    r0 = roles[0]
    hire = cost_per_added_hire(r0["hourly_wage"], r0["hours_per_week"], r0["burden_rate"], hire_one_time)
    d3.metric(f"One more {r0['name']}", f"${hire['monthly_cost']:,.0f} / month",
        help="Monthly cost of one added person in the first role, including employer taxes and insurance.")
    if hire_one_time > 0:
        d3.caption(f"Plus ${hire['one_time_cost']:,.0f} one time.")
st.caption("Profit is after paying every listed role. If the owner fills a role, it's after the owner's pay.")



# ---------- sources ----------
if t["items"] is not None:
    counts = t["items"]["status"].value_counts()
    st.caption(f"Inputs: {counts.get('sourced', 0)} sourced, {counts.get('estimate', 0)} estimated, {counts.get('placeholder', 0)} placeholder.")
    with st.expander("Where these numbers come from"):
        st.dataframe(t["items"], hide_index=True)



# ---------- capacity check ----------
check = capacity_check(be_month, capacity)
st.metric("Share of capacity needed to break even", f"{check['capacity_utilization']:.0%}",
    help="Break-even sales divided by the most your staff can deliver. Under 100% means break-even is reachable. The closer to 100%, the less room for a slow month.")
if not check["feasible"]:
    st.error("Break-even needs more than the team can deliver. Add staff hours, cut costs, or raise price.")
elif check["capacity_utilization"] > 0.8:
    st.warning("Little room for a slow month at this staffing.")



# ---------- break-even chart ----------
xs = list(range(0, int(capacity) + 1, max(1, int(capacity // 50))))
fig = go.Figure()
fig.add_scatter(x=xs, y=[price * x for x in xs], name="Revenue")
fig.add_scatter(x=xs, y=[fixed_total + variable_cost * x for x in xs], name="Total costs")
fig.add_vline(x=be_month, line_dash="dash", annotation_text="Break-even")
fig.update_layout(xaxis_title=f"{t['unit_name']}s per month", yaxis_title="Dollars per month")
st.plotly_chart(fig, use_container_width=True)



# ---------- five-year cash ----------
growth = st.sidebar.slider("Yearly sales growth", 0.0, 0.5, 0.10, 0.05, key=f"{key}_growth",
    help="How much sales grow each year, up to the most your staff can deliver.")
proj = five_year_projection(units, growth, price - variable_cost, fixed_total, capacity)   # CHANGED: capacity

months, cash, running = [], [], -cap["total"]
for row in proj:
    for _ in range(12):
        running += row["profit"] / 12
        months.append(len(months) + 1)
        cash.append(running)
payback_month = next((m for m, c in zip(months, cash) if c >= 0), None)

st.subheader("Five-year cash position")
fig2 = go.Figure()
fig2.add_scatter(x=months, y=cash, fill="tozeroy", name="Cumulative cash")
fig2.add_hline(y=0, line_dash="dash")
if payback_month:
    fig2.add_vline(x=payback_month, annotation_text=f"Payback: month {payback_month}")
fig2.update_layout(xaxis_title="Month", yaxis_title="Cumulative cash ($)")
st.plotly_chart(fig2, use_container_width=True)
if payback_month is None:
    st.warning("Not paid back within five years at these assumptions.")
st.caption("Assumes fixed costs stay flat; no inflation or added staff.")

st.caption("Planning estimates only, not financial, legal, or tax advice. Defaults are 2026 figures from the listed sources and are not quotes. Edit any number to match your situation.")