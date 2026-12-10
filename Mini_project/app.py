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
    """Outstanding balance after each payment, starting from the full loan at time 0."""
    rows = [{"Year": 0.0, "Balance": loan.principal_amount, "Loan": label}]
    for row in loan.specified_schedule():
        rows.append({
            "Year": row["time"] / loan.payments_per_year,
            "Balance": row["closing_amount"],
            "Loan": label,
        })
    return pd.DataFrame(rows)


def balance_chart(data: pd.DataFrame, colours: dict) -> alt.LayerChart:
    series = list(data["Loan"].unique())
    colour = alt.Color(
        "Loan:N",
        scale=alt.Scale(domain=series, range=[colours[s] for s in series]),
        legend=alt.Legend(orient="top", title=None) if len(series) > 1 else None,
    )
    x = alt.X("Year:Q", title="Years", axis=alt.Axis(grid=False, tickMinStep=1))
    y = alt.Y("Balance:Q", title="Outstanding balance (R)", axis=alt.Axis(format="~s", gridOpacity=0.3))

    lines = alt.Chart(data).mark_line(strokeWidth=2).encode(x=x, y=y, color=colour)

    # Hover: a vertical rule follows the pointer; each line gets a dot and a tooltip.
    hover = alt.selection_point(nearest=True, on="pointerover", fields=["Year"], empty=False)
    targets = alt.Chart(data).mark_point(size=200, opacity=0).encode(x=x, y=y).add_params(hover)
    rule = (
        alt.Chart(data)
        .mark_rule(strokeWidth=1, opacity=0.5)
        .encode(x=x)
        .transform_filter(hover)
    )
    dots = (
        alt.Chart(data)
        .mark_point(filled=True, size=80, stroke="white", strokeWidth=2)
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
    return (lines + targets + rule + dots).properties(height=380)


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


# ---------------------------------------------------------------------------- page
st.set_page_config(page_title="Home loan calculator", layout="wide")
st.title("Home loan calculator")
st.caption("Repayments in arrears. The interest rate is a nominal annual rate, compounded as often as "
           "payments are made (e.g. compounded monthly for monthly payments).")

with st.sidebar:
    st.header("Your loan")
    principal = st.number_input("Loan amount (R)", min_value=1_000.0, value=1_600_000.0, step=50_000.0, format="%.2f")
    rate_percent = st.number_input("Interest rate (% per year)", min_value=0.0, max_value=100.0, value=11.75, step=0.25, format="%.2f")
    years = st.number_input("Term (years)", min_value=1, max_value=40, value=20, step=1)
    frequency = st.selectbox("Payment frequency", list(FREQUENCIES))
    per_year, period = FREQUENCIES[frequency]
    extra_percent = st.number_input("Extra payment (% of instalment)", min_value=0.0, value=10.0, step=5.0, format="%.1f",
                                    help="Paid on top of every instalment, e.g. 10% pays 1.1 times the standard instalment.")

try:
    standard = Loan(principal, int(years), rate_percent / 100, per_year)
    extra = standard.payment_size() * extra_percent / 100
    loan = Loan(principal, int(years), rate_percent / 100, per_year, extra_payment=extra)
    n_payments = loan.number_of_payments()
    n_standard = standard.number_of_payments()
    total_interest = loan.total_interest()
    interest_saved = loan.interest_saved()
except ValueError as error:
    st.error(f"Can't calculate this loan: {error}")
    st.stop()

st.sidebar.caption(f"= {rands(extra)} extra per {period}")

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
c4.metric("Total interest", rands(total_interest))
c5.metric("Interest saved", rands(interest_saved))

# Balance over time
st.subheader("Outstanding balance over time")
mode = "dark" if st.context.theme.type == "dark" else "light"
if extra > 0:
    data = pd.concat([balance_points(standard, "Standard"), balance_points(loan, "With extra")])
else:
    data = balance_points(standard, "Standard")
st.altair_chart(balance_chart(data, COLOURS[mode]), width="stretch")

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
