import pandas as pd
import datetime as dt

def load_template(template_id, case="base"):
    df = pd.read_csv("data/business_templates.csv")
    rows = df[df["template_id"] == template_id]

    buildout_costs = rows[rows["item_kind"] == "startup"][case].sum()
    #holds non payroll fixed costs
    fixed_monthly_other = rows[rows["item_kind"] == "fixed_monthly"][case].sum()

    unit_name = rows["unit_name"].iloc[0]

    price_per_unit = rows[rows["item_kind"] == "price_per_unit"][case].iloc[0]
    variable_cost_per_unit = rows[rows["item_kind"] == "variable_per_unit"][case].iloc[0]
    max_units_per_month = rows[rows["item_kind"] == "max_units_per_month"][case].iloc[0]

    roles_df = pd.read_csv("data/template_roles.csv")
    roles = roles_df[roles_df["template_id"] == template_id].to_dict("records")

    items = rows[["item_name", "item_kind", case, "source", "last_verified", "status"]]
    items = items.rename(columns={case: "value"})

    return {
        "buildout_costs": buildout_costs,
        "fixed_monthly_other": fixed_monthly_other,
        "unit_name": unit_name,
        "price_per_unit": price_per_unit,
        "variable_cost_per_unit": variable_cost_per_unit,
        "max_units_per_month": max_units_per_month,
        "roles": roles,
        "items": items
    }


def list_templates():
    df = pd.read_csv("data/business_templates.csv")
    #one row per business, not per cost line
    return df[["template_id", "industry", "business_type"]].drop_duplicates() 


def get_assumption(name):
    df = pd.read_csv("data/assumptions.csv", parse_dates=["effective_date"])
    rows = df[(df["name"] == name) & (df["effective_date"] <= pd.Timestamp(dt.date.today()))]
    return float(rows.sort_values("effective_date")["value"].iloc[-1])


if __name__ == "__main__":
    from src.mip_engine import monthly_payroll, break_even_units, capacity_check

    t = load_template("delivery_van")
    payroll = monthly_payroll(t["roles"], 0.12, 16.90)
    fixed_total = t["fixed_monthly_other"] + payroll
    be_month, be_year = break_even_units(fixed_total, t["price_per_unit"], t["variable_cost_per_unit"])
    print(t)
    print(payroll, fixed_total, be_month)
    print(capacity_check(be_month, t["max_units_per_month"]))

    p = load_template("it_support")
    payroll = monthly_payroll(p["roles"], 0.12, 16.90)
    fixed_total = p["fixed_monthly_other"] + payroll
    be_month, be_year = break_even_units(fixed_total, p["price_per_unit"], p["variable_cost_per_unit"])
    print(p)
    print(payroll, fixed_total, be_month)
    print(capacity_check(be_month, p["max_units_per_month"]))

    print(list_templates())

    print(get_assumption("min_wage"))