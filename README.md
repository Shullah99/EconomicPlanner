# EconScope
Two planning tools for Solano County in one app.
- **MEAS:** how employment changes in one industry ripple through the county.
- **MIP:** a cost and break even planner for starting a business.

**Live app:** https://economicscenarioplanner.streamlit.app/


## MEAS: Employment Scenario Planner

- ## What it does
    - **Current Employment Status:** Solano County unemployment, the gap to a 96% employment benchmark, workers needed to close it, consumption capacity, a comparison with the state of California, and estimated annual lost wages.
    - **Investment Scenario Analysis:** pick a sector and what changes in direct jobs to see total jobs, indirect jobs, and wage impact using Type I or Type II multipliers.
    - **Where To Invest:** ranks 24 sectors by multiplier, per direct job.

- ## How to read it
    - The multiplier shows a ripple effect of additional jobs added for each direct job input, not a return on investment analysis.

    - This is to help decision makers get a fuller picture by comparing how employment changes ripple through the local economy


- ## Method
    - Type I = 1 + supplier / 100; Type II = 1 + total indirect / 100.
    - Employment gap uses an assumed 96% benchmark.

- ## Limitations
    - Multipliers are 2019 national averages, not Solano specific.
    - Growth timelines are illustrative estimates.
    - The 96% benchmark is an assumption, and one blended wage is used for all sectors.
    - Utilities ranks highest because the measure is ripple per direct job, not return per dollar or local presence.


- ## Data Sources
    - **Employment data:** U.S. Bureau of Labor Statistics LAUS series for Solano County and California, 2020-2026, not seasonally adjusted, model-based and subject to revision.
    - **Multipliers:** Economic Policy Institute (Jan 2019), "Updated employment multipliers for the U.S. economy," national averages per 100 direct jobs.
    - **Government sector:** Texas Comptroller state average (approximate), Type II only.



## MIP: Business Planner
- The focus of this planner is to give control and empowerment to small business founders by understanding their cost, revenue, and break even point before commiting money.

- ## What it does
    - Pick an industry and business (or build a custom one) and see costs breakdowns and revenue projections or edit every assumption.
    - Shows break even sales, monthly payroll, minimum startup capital (includes 6 months of runway), profit and margin, a capacity check, and a five year cash chart.
    - Every default is labeled sourced, estimate, or placeholder, with its source and date.

- ## Method of Calculation
    - Break-even units = fixed monthly / ( price - variable cost per unit)

- ## Included starting businesses: 
    - local delivery, managed IT support

- ## MIP data sources
    - California minimum wage: Department of Industrial Relations
    - Employer payroll taxes: EDD, IRS (FICA, FUTA), WCIRB statewide average workers' comp
    - Vehicle and insurance costs: CarGurus, KBB and TrueCar, Insureon, ARPHost, N-able, NinjaOne, Atera
    - IT service pricing: 2026 survey of MSP pricing
    - IRS standard mileage rate; City of Fairfield permit fees

- ## MIP limitations
    - Many defaults are published averages or estimates, not quotes.
    - Fixed costs stay flat in the five-year projection; no inflation or added staff.
    - Startup capital assumes six months of costs with no sales by default.
    - Planning estimates only, not financial, legal, or tax advice.
    - Most defaults are California or national averages. Only the permit fee is specific to Solano.
    - Workers' comp uses the statewide average, not class specific rates.
    - Some inputs are placeholders and are labeled as such.



## Tech Stack
Python | Pandas | Requests | python-dotenv | Streamlit | Plotly

## Roadmap
- More business defaults to be added to MIP
- CPI and real GDP to be added to MEAS for consumer living standards
- Funding sources for MIP

## Author
- **Frandu Taylor**