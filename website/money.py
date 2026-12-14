import numpy as np
import matplotlib.pyplot as plt

n = 6
months = 12*n
growth = 0.30

# Equipment costs: Small, Medium, Large
p = np.array([51000,110000, 228000])/1.1677
markup = 0.4
selling_price = p * (1 + markup)

# Installation workload (person-days)
engineer_days = np.array([7, 13, 24])
technician_days = np.array([15, 34, 67])

# Workforce capacity
working_days = 220
utilisation = 0.80
monthly_capacity = working_days * utilisation / 12

# Recruitment planning
planning_horizon = 3  # Months ahead
min_engineers = 1
min_technicians = 2

# Maintenance
maintenance_rate = 0.02
maintenance_technician_days = 1.0

# Salaries
ceo_salary = 45000
engineer_salary = 42000
technician_salary = 35000
employer_oncost = 0.13

# Installation-dependent costs
consumables_rate = 0.015
travel_per_installation = 1500

# Fixed operating costs
monthly_fixed_costs = 8200
commercial_rates = 6000
quarterly_it = 500
annual_website = 1500

# Pre-start expenditure
prestart_legal = 10000
prestart_equipment = 20000
prestart_website = 2500
prestart_costs = prestart_legal + prestart_equipment + prestart_website

# Monthly sales: Small, Medium, Large
sales = np.zeros((months, 3), dtype=int)

# Year 1
sales[2]  = [1,0,0]
sales[4]  = [0,1,0]
sales[7]  = [1,0,0]
sales[10] = [1,0,0]

# Year 2
sales[12] = [1,0,0]
sales[13] = [0,1,0]
sales[14] = [1,0,0]
sales[15] = [2, 0,0]
sales[16] = [0,0,1]
sales[18] = [0,1,0]
sales[19] = [0,1,0]
sales[20] = [1,1,0]
sales[22] = [1,0,0]
sales[23] = [1,0,0]

# Years 3-5: 30% growth
for y in range(2, n):
    previous = sales[(y-1)*12:y*12].sum(axis=0)
    annual = np.rint(previous * (1 + growth)).astype(int)

    for size in range(3):
        if annual[size] > 0:
            distribution = np.linspace(0,11, annual[size], dtype=int)
            for month in distribution:
                sales[y*12 + month, size] += 1

maintenance_revenue = np.zeros(months)
maintenance_visits = np.zeros(months)

for month in range(months):
    for previous in range(month - 4, -1, -4):
        maintenance_revenue[month] += (sales[previous] @ selling_price) * maintenance_rate / 3
        maintenance_visits[month] += sales[previous].sum()

active_sites = np.cumsum(sales.sum(axis=1))

# --------------------------------------------------
# MONTHLY WORKLOAD
# --------------------------------------------------
engineer_workload = sales @ engineer_days
technician_workload = sales @ technician_days + maintenance_visits * maintenance_technician_days

# --------------------------------------------------
# MONTHLY RECRUITMENT
# --------------------------------------------------

def predict_staff(workload, initial_staff):
    staff = np.zeros(months, dtype=int)
    current_staff = initial_staff

    for month in range(months):
        end = min(month + planning_horizon, months)

        future_workload = workload[month:end].sum()
        available_per_employee = (end - month) * monthly_capacity
        required = int(np.ceil(future_workload / available_per_employee))

        current_staff = max(current_staff, required)
        staff[month] = current_staff

    return staff

e = predict_staff(engineer_workload, min_engineers)
t = predict_staff(technician_workload, min_technicians)

# --------------------------------------------------
# MONTHLY REVENUE AND COSTS
# --------------------------------------------------

installation_revenue = sales @ selling_price
equipment_costs = sales @ p

consumables = equipment_costs * consumables_rate
travel = sales.sum(axis=1) * travel_per_installation

revenue = installation_revenue + maintenance_revenue
variable_costs = equipment_costs + consumables + travel

salary_costs = (ceo_salary + engineer_salary * e + technician_salary * t) / 12 * (1 + employer_oncost)

fixed_costs = np.full(months, monthly_fixed_costs)

# Commercial rates: every March
for month in range(months):
    if month % 12 == 2:
        fixed_costs[month] += commercial_rates

# Quarterly IT contractor
for month in range(2, months, 3):
    fixed_costs[month] += quarterly_it

# Annual website updates
for month in range(11, months, 12):
    fixed_costs[month] += annual_website

# Monthly operating profit
monthly_profit = revenue - variable_costs - salary_costs - fixed_costs

# --------------------------------------------------
# YEAR 0 AND CUMULATIVE PROFIT
# --------------------------------------------------

# Time axis: 0 = before operations, 1 = end of Year 1
time = np.arange(months + 1) / 12

# Year 0 includes pre-start expenditure
cumulative_profit = np.concatenate(([-prestart_costs], -prestart_costs + np.cumsum(monthly_profit)))

# Profit values at the end of each year
year_points = np.arange(n + 1)
year_profit = cumulative_profit[year_points * 12]

# Staffing at the beginning and end of each month
staff_time = np.arange(months + 1) / 12
engineer_plot = np.r_[e, e[-1]]
technician_plot = np.r_[t, t[-1]]

for year in range(n):
    start = year * 12
    end = (year + 1) * 12

    print(f"Year {year+1}: Installations = {sales[start:end].sum()}, Engineers = {e[end-1]}, Technicians = {t[end-1]}, Annual operating profit = £{monthly_profit[start:end].sum():,.0f}, Cumulative = £{year_profit[year+1]:,.0f}")

# Recruitment events
print("\nRecruitment schedule:")

for month in range(months):
    previous_e = min_engineers if month == 0 else e[month-1]
    previous_t = min_technicians if month == 0 else t[month-1]

    if e[month] > previous_e:
        print(f"Year {month//12+1}, Month {month%12+1}: Hire {e[month]-previous_e} engineer(s)")
    if t[month] > previous_t:
        print(f"Year {month//12+1}, Month {month%12+1}: Hire {t[month]-previous_t} technician(s)")


# --------------------------------------------------
# COMPANY VALUATION - DISCOUNTED CASH FLOW
# --------------------------------------------------

annual_equipment_capex = 5000
equipment_life = 10
corporation_tax = 0.125
wacc = 0.15
perpetual_growth = 0.02

# Annual operating profit before depreciation and taxes
ebitda = monthly_profit.reshape(n, 12).sum(axis=1)

# New equipment: £5,000 at the beginning of every year
capex = np.full(n, annual_equipment_capex, dtype=float)

# Straight-line depreciation over five years
depreciation = np.array([annual_equipment_capex / equipment_life * min(year + 1, equipment_life) for year in range(n)])

# Earnings before interest and tax
ebit = ebitda - depreciation

# Simplified corporation tax, without loss carryforwards
tax = np.maximum(ebit, 0) * corporation_tax

# Free cash flow to the firm, assuming no change in working capital
fcff = ebit - tax + depreciation - capex

# Discount the annual free cash flows
years = np.arange(1, n + 1)
discounted_fcff = fcff / (1 + wacc)**years

# Gordon growth terminal value
terminal_value = fcff[-1] * (1 + perpetual_growth) / (wacc - perpetual_growth)
discounted_terminal_value = terminal_value / (1 + wacc)**n

# Enterprise value and adjusted project value
enterprise_value = discounted_fcff.sum() + discounted_terminal_value
adjusted_project_value = enterprise_value - prestart_costs

print("\nCOMPANY VALUATION")
print(f"Present value of forecast cash flows: £{discounted_fcff.sum():,.0f}")
print(f"Terminal value at end of Year {n}: £{terminal_value:,.0f}")
print(f"Present value of terminal value: £{discounted_terminal_value:,.0f}")
print(f"Enterprise value: £{enterprise_value:,.0f}")
print(f"Value after pre-start costs: £{adjusted_project_value:,.0f}")

# Sensitivity analysis
wacc = 0.15
growth_rate = 0.03

print("\nDCF SENSITIVITY ANALYSIS (£)")
value = np.sum(fcff / (1 + wacc)**years) + fcff[-1] * (1 + growth_rate) / (wacc - growth_rate) / (1 + wacc)**n
print(f"WACC {wacc:.0%}: g={growth_rate:.0%}: £{value:,.0f}")


from matplotlib.ticker import MaxNLocator, MultipleLocator, FuncFormatter

yearly_profit = monthly_profit.reshape(n, 12).sum(axis=1)
fig, axes = plt.subplots(2, 2, figsize=(13, 8), sharex=True, layout="constrained")

colors = {"cumulative": "tomato", "monthly": "royalblue", "engineers": "seagreen", "technicians": "mediumpurple"}

for ax in axes.flat:
    ax.set_xlim(0, n)
    ax.set_xticks(np.arange(n + 1))
    ax.grid(axis="y", linestyle="--", linewidth=0.6, alpha=0.5)
    ax.grid(axis="x", linestyle=":", linewidth=0.5, alpha=0.3)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(axis="both", direction="out", length=4, labelsize=10)
    ax.set_xlabel("Year", fontsize=11)

# Cumulative profit
ax = axes[0,0]
ax.plot(time, cumulative_profit / 1000, linewidth=2, color=colors["cumulative"])
ax.scatter(year_points, year_profit / 1000, s=45, color=colors["cumulative"], edgecolor="white", linewidth=0.8, zorder=3)
ax.annotate("Pre-start: -£32.5k", xy=(0, -prestart_costs / 1000), xytext=(0.5, prestart_costs / 1000 + 100), arrowprops=dict(arrowstyle="->", color="gray"), fontsize=9)

# Last upward crossing of cumulative profit
crossings = np.where((cumulative_profit[:-1] < 0) & (cumulative_profit[1:] >= 0))[0]

if len(crossings) > 0:
    month = crossings[-1] + 1
    axes[0, 0].scatter(time[month], cumulative_profit[month] / 1000, color="black", s=60, zorder=5)
    axes[0, 0].axvline(time[month], color="black", linestyle="--", linewidth=1, alpha=0.6)
    axes[0, 0].annotate(f"Break-even: {month} months", xy=(time[month], cumulative_profit[month] / 1000), xytext=(10, 15), textcoords="offset points", fontsize=10, fontweight="bold")
    print(f"Break-even reached after {month} months")
else:
    print("No break-even point reached within the forecast period.")

ax.fill_between(time, cumulative_profit/1000, step="post", color=colors["cumulative"], alpha=0.08)
ax.axhline(0, color="black", linewidth=0.9)
ax.set_title("Cumulative profit", fontsize=13, fontweight="bold", pad=12)
ax.set_ylabel("Cumulative profit [k£]", fontsize=11)
ax.yaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x:,.0f}"))

# Monthly profit
ax = axes[1,0]
ax.plot(np.arange(1, months + 1) / 12, monthly_profit / 1000, linewidth=1.6, color=colors["monthly"])
ax.axhline(0, color="black", linewidth=0.9)
ax.set_title("Monthly operating profit", fontsize=13, fontweight="bold", pad=12)
ax.set_ylabel("Monthly profit [k£]", fontsize=11)
ax.yaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x:,.0f}"))

# Engineers
ax = axes[0,1]
ax.step(staff_time, engineer_plot, where="post", linewidth=2, color=colors["engineers"])
ax.fill_between(staff_time, engineer_plot, step="post", color=colors["engineers"], alpha=0.08)
ax.set_title("Engineering workforce", fontsize=13, fontweight="bold", pad=12)
ax.set_ylabel("Number of engineers", fontsize=11)
ax.yaxis.set_major_locator(MaxNLocator(integer=True))
ax.set_ylim(0, max(engineer_plot) + 1)

# Technicians
ax = axes[1,1]
ax.step(staff_time, technician_plot, where="post", linewidth=2, color=colors["technicians"])
ax.fill_between(staff_time, technician_plot, step="post", color=colors["technicians"], alpha=0.08)
ax.set_title("Technical workforce", fontsize=13, fontweight="bold", pad=12)
ax.set_ylabel("Number of technicians", fontsize=11)
ax.yaxis.set_major_locator(MaxNLocator(integer=True))
ax.set_ylim(0, max(technician_plot) + 1)

# Year markers across all plots
for ax in axes.flat:
    for year in range(1, n):
        ax.axvline(year, color="gray", linestyle=":", linewidth=0.7, alpha=0.35)

# fig.suptitle(f"Financial and Workforce Forecasts", fontsize=15, fontweight="bold")
plt.savefig("profitability.png", dpi=300, bbox_inches="tight")
# plt.show()



from matplotlib.ticker import FuncFormatter

# RECUPERA Energies branding
navy = "#102B46"
blue = "#176A96"
cyan = "#38B6D8"
red = "#D56B72"
light_blue = "#EAF6FA"
grey = "#64748B"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.titlesize": 16, "axes.labelsize": 11, "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white"})

fig, ax = plt.subplots(figsize=(15, 9))

month_time = np.arange(1, months + 1) / 12
crossings = np.where((cumulative_profit[:-1] < 0) & (cumulative_profit[1:] >= 0))[0]

ax.set_xlim(0, n)
ax.set_xticks(np.arange(n + 1))
ax.grid(axis="y", color="#DCE6EC", linewidth=0.8)
ax.set_axisbelow(True)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.spines["left"].set_visible(False)
ax.tick_params(axis="both", length=0, pad=9, colors=grey)
ax.yaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x:,.0f}"))
ax.axhline(0, color=navy, linewidth=1.1)

# Cumulative profitability
ax.plot(time, cumulative_profit / 1000, color=blue, linewidth=3, solid_capstyle="round", zorder=3)
ax.fill_between(time, cumulative_profit / 1000, 0, where=cumulative_profit >= 0, color=cyan, alpha=0.16, interpolate=True)
ax.fill_between(time, cumulative_profit / 1000, 0, where=cumulative_profit < 0, color=red, alpha=0.10, interpolate=True)
ax.scatter(year_points, year_profit / 1000, s=55, color=blue, edgecolors="white", linewidth=1.5, zorder=5)

if len(crossings) > 0:
    month = crossings[-1] + 1
    ax.scatter(time[month], cumulative_profit[month] / 1000, s=95, color=cyan, edgecolors=navy, linewidth=1.4, zorder=6)
    ax.annotate(f"Break-even | Month {month}", xy=(time[month], cumulative_profit[month] / 1000), xytext=(-120, 40), textcoords="offset points", fontsize=11, fontweight="bold", color=navy, arrowprops={"arrowstyle": "-", "color": navy, "lw": 1.2})

ax.annotate(f"£{year_profit[-1]/1000:,.0f}k", xy=(n, year_profit[-1] / 1000), xytext=(-12, 13), textcoords="offset points", ha="right", fontsize=14, fontweight="bold", color=blue)
ax.set_title("Cumulative profit", color=navy, fontweight="bold", pad=18)
ax.set_ylabel("Cumulative profit (£k)", color=grey)
ax.margins(y=0.17)

# Annual separators
for year in range(1, n):
    ax.axvline(year, color="#CBD5E1", linestyle="--", linewidth=0.8, alpha=0.7)

# Header and methodology note
fig.supxlabel("Seven-year financial projections | GBP | Before corporation tax and additional annual equipment CapEx", fontsize=9, color=grey, y=-0.025)

plt.savefig("investors_court.png", dpi=300, bbox_inches="tight")
# plt.show()


from matplotlib.ticker import FuncFormatter

# RECUPERA Energies - Annual EBITDA
years = np.arange(1, n + 1)

navy = "#102B46"
blue = "#176A96"
cyan = "#38B6D8"
red = "#D56B72"
grey = "#64748B"

fig, ax = plt.subplots(figsize=(12, 6))
fig.patch.set_facecolor("white")

bar_colors = [blue if value >= 0 else red for value in ebitda]
bars = ax.bar(years, ebitda / 1000, width=0.65, color=bar_colors, edgecolor="none", zorder=3)

# Value labels
for bar, value in zip(bars, ebitda):
    height = value / 1000
    offset = 10 if height >= 0 else -10
    ax.annotate(f"{'-' if value < 0 else ''}£{abs(value)/1000:,.0f}k", xy=(bar.get_x() + bar.get_width()/2, height), xytext=(0, offset), textcoords="offset points", ha="center", va="bottom" if height >= 0 else "top", fontsize=11, fontweight="bold", color=navy)

# Formatting
ax.axhline(0, color=navy, linewidth=1.2)
ax.grid(axis="y", color="#DCE6EC", linewidth=0.8)
ax.set_axisbelow(True)

ax.set_xticks(years)
ax.set_xticklabels([f"Year {year}" for year in years])
ax.set_ylabel("Annual EBITDA (£k)", fontsize=12, color=grey)
ax.yaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x:,.0f}"))

ax.set_title("RECUPERA ENERGIES  |  EBITDA FORECAST", loc="left", fontsize=18, fontweight="bold", color=navy, pad=22)
ax.text(0, 1.01, "Seven-year projected earnings before interest, taxes, depreciation and amortisation", transform=ax.transAxes, fontsize=10, color=grey)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.spines["left"].set_visible(False)
ax.tick_params(axis="both", length=0, pad=10, colors=grey)
ax.margins(y=0.18)

plt.tight_layout()
plt.savefig("ebitda.png", dpi=300, bbox_inches="tight")