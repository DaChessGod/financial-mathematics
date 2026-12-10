"""Home loan calculator: a Streamlit page on top of the Loan class.

Run it from the Mini_project folder:
    streamlit run app.py
"""
import altair as alt
import pandas as pd
import streamlit as st

from home_loan_calculator import Loan

# Payment frequency: label -> (payments per year, name of one period)
FREQUENCIES = {
    "Monthly": (12, "month"),
    "Fortnightly": (26, "fortnight"),
    "Weekly": (52, "week"),
    "Quarterly": (4, "quarter"),
    "Twice a year": (2, "half-year"),
    "Annually": (1, "year"),
}

# Series colours: slot 1 (blue) and slot 2 (orange) of a validated categorical palette,
# with separate steps for light and dark mode.
COLOURS = {
    "light": {"Standard": "#257de0", "With extra": "#f47230"},
    "dark": {"Standard": "#338ced", "With extra": "#e76624"},
}


# Ink for the hover rule, and the surface colour used as a ring around hover dots.
THEME = {
    "light": {"ink": "#191919", "surface": "#ffffff"},
    "dark": {"ink": "#efefef", "surface": "#191919"},
}


def rands(amount: float) -> str:
    return f"R{amount:,.2f}"


def years_and_months(n_payments: int, payments_per_year: int) -> str:
    """A number of payments as years and months (rounded to the nearest month)."""
    years, months = divmod(round(n_payments * 12 / payments_per_year), 12)
    parts = []
    if years:
        parts.append(f"{years} yr")
    if months:
        parts.append(f"{months} mo")
    return " ".join(parts) or "0 mo"


def balance_points(loan: Loan, label: str) -> pd.DataFrame:
    """Outstanding balance and total interest paid so far after each payment, from time 0."""
    rows = [{"Year": 0.0, "Balance": loan.principal_amount, "Interest": 0.0, "Loan": label}]
    interest_so_far = 0.0
    for row in loan.specified_schedule():
        interest_so_far += row["interest_paid"]
        rows.append({
            "Year": row["time"] / loan.payments_per_year,
            "Balance": row["closing_amount"],
            "Interest": interest_so_far,
            "Loan": label,
        })
    return pd.DataFrame(rows)


def balance_chart(data: pd.DataFrame, colours: dict, height: int = 380,
                  x_max: float = None, y_max: float = None) -> alt.LayerChart:
    """Balance over time. Pass x_max / y_max to fix the axes, so several charts share a scale."""
    series = list(data["Loan"].unique())
    colour = alt.Color(
        "Loan:N",
        scale=alt.Scale(domain=series, range=[colours[s] for s in series]),
        legend=alt.Legend(orient="top", title=None) if len(series) > 1 else None,
    )
    x_scale = alt.Scale(domain=[0, x_max], nice=False) if x_max else alt.Undefined
    y_scale = alt.Scale(domain=[0, y_max]) if y_max else alt.Undefined
    x = alt.X("Year:Q", title="Years", scale=x_scale, axis=alt.Axis(grid=False, tickMinStep=1))
    y = alt.Y("Balance:Q", title="Outstanding balance (R)", scale=y_scale,
              axis=alt.Axis(format="~s", gridOpacity=0.3))

    lines = alt.Chart(data).mark_line(strokeWidth=2).encode(x=x, y=y, color=colour)

    # Hover: a vertical rule follows the pointer; each line gets a dot and a tooltip.
    hover = alt.selection_point(nearest=True, on="pointerover", fields=["Year"], empty=False)
    targets = alt.Chart(data).mark_point(size=200, opacity=0).encode(x=x, y=y).add_params(hover)
    rule = (
        alt.Chart(data)
        .mark_rule(strokeWidth=1, opacity=0.5, color=THEME[mode]["ink"])
        .encode(x=x)
        .transform_filter(hover)
    )
    dots = (
        alt.Chart(data)
        .mark_point(filled=True, size=80, stroke=THEME[mode]["surface"], strokeWidth=2)
        .encode(
            x=x,
            y=y,
            color=colour,
            tooltip=[
                alt.Tooltip("Loan:N"),
                alt.Tooltip("Year:Q", format=".2f", title="Year"),
                alt.Tooltip("Balance:Q", format=",.2f", title="Balance (R)"),
            ],
        )
        .transform_filter(hover)
    )
    return (lines + targets + rule + dots).properties(height=height)


def schedule_table(loan: Loan) -> pd.DataFrame:
    table = pd.DataFrame(loan.specified_schedule())
    return table.rename(columns={
        "time": "Payment no.",
        "opening_amount": "Opening balance",
        "interest_paid": "Interest",
        "principal_paid": "Principal",
        "total payment": "Payment",
        "closing_amount": "Closing balance",
    })


def build_loans(principal: float, years: int, rate: float, per_year: int, extra_percent: float):
    """The standard loan, and the same loan with an extra payment of `extra_percent` of its own instalment."""
    standard = Loan(principal, years, rate, per_year)
    extra = standard.payment_size() * extra_percent / 100
    loan = Loan(principal, years, rate, per_year, extra_payment=extra)
    return standard, loan


def balance_data(standard: Loan, loan: Loan) -> pd.DataFrame:
    if loan.extra_payment > 0:
        return pd.concat([balance_points(standard, "Standard"), balance_points(loan, "With extra")])
    return balance_points(standard, "Standard")


def per_rand_text(loan: Loan, standard: Loan) -> tuple[str, str]:
    """'Repaid per R1 borrowed': the figure, and a sentence explaining it."""
    per_rand = loan.repaid_per_rand_borrowed()
    explanation = (f"For every R1 you borrow, you pay back R{per_rand:.2f} in total: "
                   f"the R1 itself plus R{per_rand - 1:.2f} in interest.")
    if loan.extra_payment > 0:
        explanation += f" Without the extra payment it would be R{standard.repaid_per_rand_borrowed():.2f}."
    return f"R{per_rand:.2f}", explanation


def extra_return_text(loan: Loan) -> tuple[str, str]:
    """'Interest saved per R1 extra': the figure, and a sentence explaining it."""
    ratio = loan.interest_saved_per_rand_extra()
    if ratio is None:
        return "–", "Add an extra payment to see how much interest each extra rand saves."
    return (f"R{ratio:.2f}",
            f"Every R1 you pay on top of the standard instalment saves you R{ratio:.2f} in interest "
            f"(R{loan.interest_saved():,.0f} saved for R{loan.total_extra_paid():,.0f} paid extra in total).")


# ---------------------------------------------------------------------------- page
st.set_page_config(page_title="Home loan calculator", layout="wide")

if "page" not in st.session_state:
    st.session_state.page = "calculator"

with st.sidebar:
    st.header("Your loan")
    principal = st.number_input("Loan amount (R)", min_value=1_000.0, value=1_600_000.0, step=50_000.0, format="%.2f")
    rate_percent = st.number_input("Interest rate (% per year)", min_value=0.0, max_value=100.0, value=11.75, step=0.25, format="%.2f")
    years = int(st.number_input("Term (years)", min_value=1, max_value=40, value=20, step=1))
    frequency = st.selectbox("Payment frequency", list(FREQUENCIES))
    per_year, period = FREQUENCIES[frequency]
    extra_percent = st.number_input("Extra payment (% of instalment)", min_value=0.0, value=10.0, step=1.0, format="%.1f",
                                    help="Paid on top of every instalment, e.g. 10% pays 1.1 times the standard instalment.")

rate = rate_percent / 100
mode = "dark" if st.context.theme.type == "dark" else "light"

try:
    standard, loan = build_loans(principal, years, rate, per_year, extra_percent)
    n_payments = loan.number_of_payments()
    n_standard = standard.number_of_payments()
except ValueError as error:
    st.error(f"Can't calculate this loan: {error}")
    st.stop()

st.sidebar.caption(f"= {rands(loan.extra_payment)} extra per {period}")


def calculator_page():
    st.title("Home loan calculator")
    st.caption("Repayments in arrears. The interest rate is a nominal annual rate, compounded as often as "
               "payments are made (e.g. compounded monthly for monthly payments).")

    b1, b2, b3, b4, b5 = st.columns(5)
    if b1.button("Compare different starting principals", width="stretch"):
        st.session_state.page = "compare"
        st.rerun()
    if b2.button("Compare different interest rates", width="stretch"):
        st.session_state.page = "compare_rates"
        st.rerun()
    if b3.button("Compare different terms", width="stretch"):
        st.session_state.page = "compare_terms"
        st.rerun()
    if b4.button("Compare payment frequencies", width="stretch"):
        st.session_state.page = "compare_frequencies"
        st.rerun()
    if b5.button("Compare extra payments", width="stretch"):
        st.session_state.page = "compare_extras"
        st.rerun()

    # Headline figures
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Standard instalment", rands(loan.payment_size()))
    c2.metric(f"You pay each {period}", rands(loan.actual_payment))
    payments_saved = n_standard - n_payments
    c3.metric(
        "Paid off in",
        years_and_months(n_payments, per_year),
        delta=f"{years_and_months(payments_saved, per_year)} sooner" if payments_saved else None,
    )
    c3.caption(f"{n_payments:,} payments")
    c4.metric("Total interest", rands(loan.total_interest()))
    c5.metric("Interest saved", rands(loan.interest_saved()))

    # Balance over time
    st.subheader("Outstanding balance over time")
    s1, s2 = st.columns(2)
    value, explanation = per_rand_text(loan, standard)
    s1.metric("Repaid per R1 borrowed", value)
    s1.caption(explanation)
    value, explanation = extra_return_text(loan)
    s2.metric("Interest saved per R1 extra", value)
    s2.caption(explanation)
    st.altair_chart(balance_chart(balance_data(standard, loan), COLOURS[mode]), width="stretch")

    # Full schedule
    st.subheader("Repayment schedule")
    table = schedule_table(loan)
    money_columns = ["Opening balance", "Interest", "Principal", "Payment", "Closing balance"]
    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
        column_config={col: st.column_config.NumberColumn(format="R %.2f") for col in money_columns},
    )
    st.download_button(
        "Download schedule as CSV",
        table.to_csv(index=False).encode("utf-8"),
        file_name="repayment_schedule.csv",
        mime="text/csv",
    )


def make_case(card_title: str, table_label: str, case_principal: float, case_rate: float,
              side: int, case_years: int = None, case_per_year: int = None,
              case_extra_percent: float = None) -> dict:
    """One loan to compare: its standard and with-extra versions, plus labels for the card and table.
    `side` is -1 / 0 / +1 for below / equal to / above your own loan (it sets the line colour).
    Term, payment frequency and extra payment (%) default to the sidebar's."""
    case_years = years if case_years is None else case_years
    case_per_year = per_year if case_per_year is None else case_per_year
    case_extra_percent = extra_percent if case_extra_percent is None else case_extra_percent
    case_standard, case_loan = build_loans(case_principal, case_years, case_rate, case_per_year, case_extra_percent)
    return {
        "card_title": card_title,
        "per_year": case_per_year,
        "period": next(name for m, name in FREQUENCIES.values() if m == case_per_year),
        "is_yours": side == 0,
        "side": side,
        "table_label": table_label,
        "standard": case_standard,
        "loan": case_loan,
        "n_payments": case_loan.number_of_payments(),
        "n_standard": case_standard.number_of_payments(),
    }


# Diverging colours for the scenario lines: blue for scenarios below yours, red for scenarios
# above, darker the further from yours. Your own loan is a neutral dark (light) ink line.
# Arms are listed from nearest to furthest from your loan.
DIVERGING = {
    "light": {"below": ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0f4a96"], "yours": "#191919",
              "above": ["#f4a0a0", "#f07373", "#ec4647", "#c8302f", "#a32021"]},
    "dark": {"below": ["#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac"], "yours": "#efefef",
             "above": ["#f6b0b0", "#f08a8a", "#eb6263", "#d04546", "#b52a2b"]},
}


def arm_steps(arm: list[str], k: int) -> list[str]:
    """k colours from one arm, nearest first, spread as far apart as possible."""
    if k == 0:
        return []
    if k == 1:
        return [arm[len(arm) // 2]]
    return [arm[round(i * (len(arm) - 1) / (k - 1))] for i in range(k)]


def scenario_colours(cases: list[dict]) -> list[str]:
    """A colour per case, in the same order as `cases` (lowest to highest). Cases below yours are
    blue, above yours red, yours (if it is one of the cases) neutral."""
    palette = DIVERGING[mode]
    n_below = sum(1 for case in cases if case["side"] < 0)
    n_above = sum(1 for case in cases if case["side"] > 0)
    below = arm_steps(palette["below"], n_below)[::-1]      # furthest first
    above = arm_steps(palette["above"], n_above)
    middle = [palette["yours"]] if any(case["is_yours"] for case in cases) else []
    return below + middle + above


def scenarios_chart(cases: list[dict], measure: str = "Balance") -> alt.LayerChart:
    """One line per scenario, with the extra payment: the outstanding balance (measure="Balance") or
    the total interest paid so far (measure="Interest"). Your own loan is drawn thicker."""
    frames = []
    for case in cases:
        points = balance_points(case["loan"], case["table_label"])
        points["Yours"] = case["is_yours"]
        frames.append(points)
    data = pd.concat(frames)
    order = [case["table_label"] for case in cases]

    colour = alt.Color("Loan:N", sort=order, title=None,
                       scale=alt.Scale(domain=order, range=scenario_colours(cases)),
                       legend=alt.Legend(orient="top", direction="horizontal"))
    width = alt.condition(alt.datum.Yours, alt.value(3.5), alt.value(1.75))
    x_max = max(max(case["loan"].number_of_years, case["n_payments"] / case["per_year"]) for case in cases)
    x = alt.X("Year:Q", title="Years", scale=alt.Scale(domain=[0, x_max], nice=False),
              axis=alt.Axis(grid=False, tickMinStep=1))
    y_title = "Outstanding balance (R)" if measure == "Balance" else "Total interest paid so far (R)"
    y = alt.Y(f"{measure}:Q", title=y_title, axis=alt.Axis(format="~s", gridOpacity=0.3))

    lines = alt.Chart(data).mark_line().encode(x=x, y=y, color=colour, strokeWidth=width, detail="Loan:N")

    hover = alt.selection_point(nearest=True, on="pointerover", fields=["Year"], empty=False)
    targets = alt.Chart(data).mark_point(size=200, opacity=0).encode(x=x, y=y).add_params(hover)
    rule = (alt.Chart(data).mark_rule(strokeWidth=1, opacity=0.5, color=THEME[mode]["ink"])
            .encode(x=x).transform_filter(hover))
    dots = (
        alt.Chart(data)
        .mark_point(filled=True, size=70, stroke=THEME[mode]["surface"], strokeWidth=2)
        .encode(
            x=x, y=y, color=colour,
            tooltip=[
                alt.Tooltip("Loan:N", title="Scenario"),
                alt.Tooltip("Year:Q", format=".2f", title="Year"),
                alt.Tooltip(f"{measure}:Q", format=",.2f", title=y_title),
            ],
        )
        .transform_filter(hover)
    )
    return (lines + targets + rule + dots).properties(height=420)


def scenario_details(case: dict):
    """The full card for one scenario: statistics, standard-vs-extra chart and key figures."""
    case_loan = case["loan"]
    with st.container(border=True):
        st.markdown(f"**{case['card_title']}**")
        left, right = st.columns([2, 1])
        with left:
            chart = balance_chart(balance_data(case["standard"], case_loan), COLOURS[mode],
                                  height=320, x_max=max(case_loan.number_of_years, case["n_payments"] / case["per_year"]))
            st.altair_chart(chart, width="stretch")
        with right:
            value, explanation = per_rand_text(case_loan, case["standard"])
            st.metric("Repaid per R1 borrowed", value)
            st.caption(explanation)
            value, explanation = extra_return_text(case_loan)
            st.metric("Saved per R1 extra", value)
            st.caption(explanation)
            saved = case["n_standard"] - case["n_payments"]
            st.markdown(
                f"You pay: **{rands(case_loan.actual_payment)}** per {case['period']} "
                f"(standard instalment {rands(case_loan.payment_size())})  \n"
                f"Paid off in: **{years_and_months(case['n_payments'], case['per_year'])}**"
                + (f" ({years_and_months(saved, case['per_year'])} sooner)" if saved else "") + "  \n"
                f"Interest saved: **{rands(case_loan.interest_saved())}**"
            )


def interest_headlines(cases: list[dict]):
    """A figure per scenario: its total interest, and how much more or less that is than the reference
    scenario (yours, or the last one if yours isn't among them)."""
    reference = next((case for case in cases if case["is_yours"]), cases[-1])
    reference_interest = reference["loan"].total_interest()
    name = "yours" if reference["is_yours"] else reference["table_label"].lower()
    others = [case for case in cases if case is not reference]
    for column, case in zip(st.columns(len(others)), others):
        difference = case["loan"].total_interest() - reference_interest
        more_or_less = "more" if difference > 0 else "less"
        column.metric(
            case["table_label"],
            rands(case["loan"].total_interest()),
            delta=f"{rands(abs(difference))} {more_or_less} than {name}",
            delta_color="inverse",          # more interest is bad: red; less is good: green
            delta_arrow="up" if difference > 0 else "down",
        )
    st.caption(f"Total interest for each, compared with {name} ({rands(reference_interest)}).")


def show_comparison(cases: list[dict], label_column: str, measure: str = "Balance"):
    """One combined chart of all scenarios (with headline figures first when comparing interest),
    the summary table, then details for a chosen scenario."""
    if measure == "Interest":
        st.subheader("Total interest")
        interest_headlines(cases)
        st.subheader("Total interest paid so far")
        what = "the interest paid so far"
    else:
        st.subheader("Outstanding balance")
        what = "the balances"
    yours_colour = "white" if mode == "dark" else "black"
    if any(case["is_yours"] for case in cases):
        st.caption(f"Your own loan is the thick {yours_colour} line. Blue lines are below yours, red lines "
                   f"above, darker the further away. Hover over the chart to read off {what}.")
    else:
        st.caption("Blue lines are below your own loan, red lines above, darker the further away. "
                   f"Hover over the chart to read off {what}.")
    st.altair_chart(scenarios_chart(cases, measure), width="stretch")

    st.subheader("Summary")
    # With mixed payment frequencies, "per month" would be wrong for some rows: label per payment
    # instead, and add a per-year column so the amounts can be compared.
    mixed = len({case["per_year"] for case in cases}) > 1
    per = "payment" if mixed else period
    rows = []
    for case in cases:
        case_loan = case["loan"]
        row = {
            label_column: case["table_label"],
            "Loan amount": case_loan.principal_amount,
            "Interest rate": f"{case_loan.nominal_rate * 100:.2f}%",
        }
        if mixed:
            effective = (1 + case_loan.nominal_rate / case["per_year"]) ** case["per_year"] - 1
            row["Effective annual rate"] = f"{effective * 100:.2f}%"
        row[f"Standard instalment per {per}"] = case_loan.payment_size()
        row[f"You pay per {per}"] = case_loan.actual_payment
        if mixed:
            row["You pay per year"] = case_loan.actual_payment * case["per_year"]
        rows.append(row)
        row.update({
            "Paid off in": years_and_months(case["n_payments"], case["per_year"]),
            "Total interest": case_loan.total_interest(),
            "Interest saved": case_loan.interest_saved(),
            "Repaid per R1 borrowed": case_loan.repaid_per_rand_borrowed(),
            "Saved per R1 extra": case_loan.interest_saved_per_rand_extra(),
        })
    money = ["Loan amount", f"Standard instalment per {per}", f"You pay per {per}", "You pay per year",
             "Total interest", "Interest saved",
             "Repaid per R1 borrowed", "Saved per R1 extra"]
    st.dataframe(
        pd.DataFrame(rows),
        hide_index=True,
        width="stretch",
        column_config={col: st.column_config.NumberColumn(format="R %.2f") for col in money},
    )

    st.subheader("Details for one scenario")
    labels = [case["table_label"] for case in cases]
    default = next((case["table_label"] for case in cases if case["is_yours"]), labels[0])
    chosen = st.segmented_control("Scenario", labels, default=default, label_visibility="collapsed",
                                  key=f"details_{label_column}")
    chosen = chosen or default   # clicking the selected option again clears it; fall back to yours
    scenario_details(next(case for case in cases if case["table_label"] == chosen))


def back_button():
    if st.button("Back to calculator"):
        st.session_state.page = "calculator"
        st.rerun()


STAT_EXPLANATION = ("**Repaid per R1 borrowed** is the total you pay back for every R1 of loan (loan + interest). "
                    "**Saved per R1 extra** is the interest saved for every R1 paid on top of the standard instalment.")


def compare_page():
    back_button()
    st.title("Compare different starting principals")
    st.caption(f"The same rate, term, frequency and extra payment ({extra_percent:g}% of each loan's own "
               f"instalment), applied to 80%, 90%, 100%, 110% and 120% of {rands(principal)}.")
    st.caption(STAT_EXPLANATION + " Both are the same for all five amounts: with the extra set as a % of each "
               "loan's own instalment, every payment scales with the loan amount, so these ratios don't change.")

    cases = [
        make_case(f"{factor:.0%} of the amount: {rands(principal * factor)}", f"{factor:.0%}",
                  principal * factor, rate, side=(factor > 1) - (factor < 1))
        for factor in [0.8, 0.9, 1.0, 1.1, 1.2]
    ]
    show_comparison(cases, "Share of amount")


RATE_CHANGES = [-2.0, -1.0, -0.5, 0.0, 0.5, 1.0, 2.0]   # percentage points


def compare_rates_page():
    back_button()
    st.title("Compare different interest rates")
    st.caption(f"The same loan amount ({rands(principal)}), term, frequency and extra payment "
               f"({extra_percent:g}% of each rate's own standard instalment), at rates from 2 percentage points "
               f"below to 2 above your rate of {rate_percent:.2f}%. Each rate has its own standard instalment, "
               f"worked out to repay the loan over the full term.")
    st.caption(STAT_EXPLANATION)

    cases = []
    skipped = []
    for change in RATE_CHANGES:
        case_rate_percent = rate_percent + change
        if case_rate_percent < 0:
            skipped.append(f"{change:+g}%")
            continue
        if change == 0:
            title = f"Your rate: {case_rate_percent:.2f}%"
        else:
            title = f"{case_rate_percent:.2f}% ({change:+g} percentage points)"
        cases.append(make_case(title, "Your rate" if change == 0 else f"{change:+g}%",
                               principal, case_rate_percent / 100, side=(change > 0) - (change < 0)))
    if skipped:
        st.caption(f"Left out because the rate would be below 0%: {', '.join(skipped)}.")

    show_comparison(cases, "Change in rate")


COMPARE_TERMS = [10, 15, 20, 25, 30]   # years


def compare_terms_page():
    back_button()
    st.title("Compare different terms")
    st.caption(f"The same loan amount ({rands(principal)}), rate ({rate_percent:.2f}%), frequency and extra "
               f"payment ({extra_percent:g}% of each term's own standard instalment), repaid over 10, 15, 20, "
               f"25 or 30 years. A longer term means a lower instalment, but far more interest.")
    st.caption(STAT_EXPLANATION)
    if years not in COMPARE_TERMS:
        st.caption(f"Your term of {years} years isn't one of the five, so no line is highlighted as yours.")

    cases = []
    for term in COMPARE_TERMS:
        side = (term > years) - (term < years)
        title = f"{term}-year term" + (" (your term)" if side == 0 else "")
        cases.append(make_case(title, f"{term} years", principal, rate, side=side, case_years=term))

    show_comparison(cases, "Term")


COMPARE_FREQUENCIES = ["Annually", "Twice a year", "Quarterly", "Monthly"]   # least to most frequent


def compare_frequencies_page():
    back_button()
    st.title("Compare payment frequencies")
    effective = (1 + rate / per_year) ** per_year - 1
    st.caption(f"The same loan amount ({rands(principal)}), term ({years} years) and extra payment "
               f"({extra_percent:g}% of each frequency's own standard instalment), paid annually, twice a year, "
               f"quarterly or monthly.")
    st.caption(f"To compare fairly, every frequency is charged the **same effective annual rate** as your loan: "
               f"{effective * 100:.2f}% (your {rate_percent:.2f}% compounded {frequency.lower()}). Each frequency "
               f"gets the nominal rate that matches it, so the only difference is how often you pay: paying more "
               f"often reduces the balance sooner, so less interest builds up. The balance lines would sit almost "
               f"on top of each other, so this page compares the interest instead.")
    st.caption(STAT_EXPLANATION)
    if frequency not in COMPARE_FREQUENCIES:
        st.caption(f"Your frequency ({frequency.lower()}) isn't one of the four, so no line is highlighted as yours.")

    cases = []
    for name in COMPARE_FREQUENCIES:
        m, _ = FREQUENCIES[name]
        nominal = m * ((1 + effective) ** (1 / m) - 1)    # nominal rate, compounded m times a year
        side = (m > per_year) - (m < per_year)
        title = f"{name}" + (" (your frequency)" if side == 0 else "")
        cases.append(make_case(title, name, principal, nominal, side=side, case_per_year=m))

    show_comparison(cases, "Frequency", measure="Interest")


COMPARE_EXTRAS = [0.0, 5.0, 10.0, 20.0, 30.0, 50.0]   # % of the standard instalment


def compare_extras_page():
    back_button()
    st.title("Compare different extra payments")
    st.caption(f"The same loan amount ({rands(principal)}), rate ({rate_percent:.2f}%), term ({years} years) and "
               f"frequency, with an extra payment of 0% to 50% of the standard instalment "
               f"({rands(loan.payment_size())} per {period}) added to every payment. Your own extra "
               f"({extra_percent:g}%) is always included. The standard instalment is the same in every scenario: "
               f"only the extra changes, so a bigger extra pays the loan off sooner.")
    st.caption(STAT_EXPLANATION + " The 0% line is the loan with no extra payment.")

    percents = sorted(set(COMPARE_EXTRAS) | {extra_percent})
    cases = []
    for pct in percents:
        side = (pct > extra_percent) - (pct < extra_percent)
        extra_amount = rands(loan.payment_size() * pct / 100)
        title = f"{pct:g}% extra: {extra_amount} per {period}" if pct else "No extra payment"
        title += " (your extra)" if side == 0 else ""
        cases.append(make_case(title, f"{pct:g}% extra", principal, rate, side=side, case_extra_percent=pct))

    show_comparison(cases, "Extra payment")


if st.session_state.page == "compare":
    compare_page()
elif st.session_state.page == "compare_rates":
    compare_rates_page()
elif st.session_state.page == "compare_terms":
    compare_terms_page()
elif st.session_state.page == "compare_frequencies":
    compare_frequencies_page()
elif st.session_state.page == "compare_extras":
    compare_extras_page()
else:
    calculator_page()
