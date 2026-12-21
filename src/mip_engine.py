def break_even_units(fixed_monthly, price_per_unit, variable_cost_per_unit):

    #what gets left over from each sale to apply to fixed costs and profit
    contribution_margin = price_per_unit - variable_cost_per_unit

    if contribution_margin <= 0:
        raise ValueError("Price must be higher than variable cost per unit.")    

    #what's necessary to break even monthly and yearly
    break_even_per_month = fixed_monthly / contribution_margin

    annual_break_even = 12 * break_even_per_month

    return break_even_per_month, annual_break_even


def monthly_payroll(roles, burden_rate, min_wage):
    total = 0
    for role in roles:
        #wage cannot be less than minimum wage
        if role["hourly_wage"] < min_wage:
            raise ValueError(f"{role['name']}: wage is below the minimum wage.")

        weekly_pay = role["hourly_wage"] * role["hours_per_week"] * role["headcount"]
        monthly_pay = weekly_pay * (52 / 12)

        #burden rate is the marginal costs of additional labor outside of wages
        #i.e. insurance and so on
        rate = role.get("burden_rate", burden_rate)
        total += monthly_pay * (1 + rate)
    
    return total

def startup_capital(buildout_costs, fixed_monthly, months_of_runway=6):
    #runway refers to the amount of money need for the business to survive before it can pay for itself
    #i.e. how long before you don't need to put more money into it
    runway_costs = fixed_monthly * months_of_runway
    total = buildout_costs + runway_costs

    return {"buildout": buildout_costs,
            "runway_costs" :runway_costs, 
            "total": total}


def payback_months(total_startup_capital, monthly_profit):
    #how many months to make your money back from startup costs
    if monthly_profit <= 0:
        raise ValueError("Monthly profit must be greater than zero")
    return total_startup_capital / monthly_profit


def monthly_profit(units_sold, price_per_unit, variable_cost_per_unit, fixed_monthly):
    return units_sold* (price_per_unit - variable_cost_per_unit) - fixed_monthly


def owner_hourly_earnings(monthly_profit, owner_hours_per_week):
    owner_hours = owner_hours_per_week * (52 / 12)

    if owner_hours <= 0:
        raise ValueError("Owner hours must be greater than 0")

    return monthly_profit / owner_hours


def cost_per_added_hire(hourly_wage, hours_per_week, burden_rate, one_time_cost):
    monthly_cost = hourly_wage * hours_per_week * (52 / 12) * (1 + burden_rate)

    return {
        "monthly_cost": monthly_cost,
        "one_time_cost": one_time_cost
    }


#the idea is that can the business physically produce what's needed to break even
#if break even units is > than max units, the business cannot sustain itself
def capacity_check(break_even_units_per_month, max_units_per_month):
    #max units are the maximum employees can produce within a month
    if max_units_per_month <= 0:
            raise ValueError("Max units per month must be greater than 0")

    #Utilization is the share of capacity needed just to break even
    #0.625 means 62.5% of capacity; 1.25 means 25% more than the team can deliver
    capacity_utilization = break_even_units_per_month / max_units_per_month

    #capacity gap is the headroom or shortfall between where the business needs to be
    #and where it is
    capacity_gap = max_units_per_month - break_even_units_per_month
    #if utilization is <= to 100%, that means the business is feasible
    feasible = capacity_utilization <= 1


    return {
        "capacity_utilization": capacity_utilization,
        "feasible": feasible,
        "capacity_gap": capacity_gap
    }


def five_year_projection(year1_units_per_month, growth_rate, margin, fixed_monthly, max_units_per_month):
    #sales grow by the growth rate each year but cannot exceed capacity of the business
    #fixed costs are also assummed to remain the same, i.e. inflationn or added staff
    results = []
    annual_capacity = max_units_per_month * 12
    year1_units = year1_units_per_month * 12


    for year in range(1, 6):
        #assuming no limits on capacity, this would be how much the business would produce
        #given it's growth rate
        units_before_cap = year1_units * (1 + growth_rate)**(year - 1)

        #units accounts for growth after capacity and it takes the smaller of the two
        #i.e. if the growth units is smaller than the business capacity, there is still room for growth and vice versa
        units = min(units_before_cap, annual_capacity)

        profit = (units * margin) - (fixed_monthly * 12)

        results.append({"year": year,
                        "units": units, 
                        "profit": profit
                        })

    return results


if __name__ == "__main__":
    print(break_even_units(3000, 500, 200))

    roles = [
    {"name": "Lead detailer", "hourly_wage": 22.00, "hours_per_week": 40, "headcount": 1},
    {"name": "Part-time helper", "hourly_wage": 18.00, "hours_per_week": 20, "headcount": 2, "burden_rate": 0.10}
    ]
    print(monthly_payroll(roles, 0.15, 16.90))

    print(startup_capital(10000, 3000, 6))

    print(payback_months(28000, 2000))

    print(monthly_profit(50, 100, 20, 3000))

    print(owner_hourly_earnings(4000, 40))

    print(cost_per_added_hire(20, 40, 0.15, 500))
    print(cost_per_added_hire(18, 20, 0.15, 250))

    print(capacity_check(37.5, 60))
    print(capacity_check(37.5, 30))

    for row in five_year_projection(50, 0.10, 80, 3000, 100):
        print(row)