def break_even_units(fixed_monthly, price_per_unit, variable_cost_per_unit):

    contribution_margin = price_per_unit - variable_cost_per_unit

    if contribution_margin <= 0:
        raise ValueError("Price must be higher than variable cost per unit.")    

    break_even_per_month = fixed_monthly / contribution_margin

    annual_break_even = 12 * break_even_per_month

    return break_even_per_month, annual_break_even


def monthly_payroll(roles, burden_rate, min_wage):
    total = 0
    for role in roles:
        if role["hourly_wage"] < min_wage:
            raise ValueError(f"{role['name']}: wage is below the minimum wage.")
        weekly_pay = role["hourly_wage"] * role["hours_per_week"] * role["headcount"]
        monthly_pay = weekly_pay * (52 / 12)
        total += monthly_pay * (1 + burden_rate)
    
    return total

def startup_capital(buildout_costs, fixed_monthly, months_of_runway=6):
    runway_costs = fixed_monthly * months_of_runway
    total = buildout_costs + runway_costs

    return {"buildout": buildout_costs,
            "runway_costs" :runway_costs, 
            "total": total}

def payback_months(total_startup_capital, monthly_profit):
    if monthly_profit <= 0:
        raise ValueError("Monthly profit must be greater than zero")
    return total_startup_capital / monthly_profit

if __name__ == "__main__":
    print(break_even_units(3000, 500, 200))

    roles = [
    {"name": "Lead detailer", "hourly_wage": 22.00, "hours_per_week": 40, "headcount": 1},
    {"name": "Part-time helper", "hourly_wage": 18.00, "hours_per_week": 20, "headcount": 2},
    ]
    print(monthly_payroll(roles, 0.15, 16.90))

    print(startup_capital(10000, 3000, 6))

    print(payback_months(28000, 2000))