"""Tests for the Loan class. Run from this folder with:  python -m pytest"""
import pytest

from loan import Loan

FREQUENCIES = [1, 2, 4, 12, 26, 52]
RATES = [0, 0.05, 0.1175, 0.15]


# ------------------------------------------------------------------ properties of every loan
@pytest.mark.parametrize("payments_per_year", FREQUENCIES)
@pytest.mark.parametrize("rate", RATES)
@pytest.mark.parametrize("years", [1, 5, 10, 20, 30])
def test_standard_loan_has_exactly_years_times_frequency_payments(years, rate, payments_per_year):
    # Catches the floating point bug that added an extra R0.00 payment at the end.
    loan = Loan(1_000_000, years, rate, payments_per_year)
    assert loan.number_of_payments() == years * payments_per_year


@pytest.mark.parametrize("extra", [0, 1, 500, 2000, 50_000])
@pytest.mark.parametrize("payments_per_year", [1, 12, 52])
def test_schedule_ends_at_zero_and_repays_the_principal(extra, payments_per_year):
    loan = Loan(1_600_000, 20, 0.1175, payments_per_year, extra_payment=extra)
    schedule = loan.specified_schedule()
    assert schedule[-1]["closing_amount"] == pytest.approx(0, abs=1e-6)
    assert sum(row["principal_paid"] for row in schedule) == pytest.approx(1_600_000)
    assert all(row["total payment"] > 0.01 for row in schedule)       # no R0.00 rows


def test_extra_zero_gives_the_standard_schedule():
    assert (Loan(100_000, 10, 0.1, 12, extra_payment=0).specified_schedule()
            == Loan(100_000, 10, 0.1, 12).specified_schedule())
    assert Loan(100_000, 10, 0.1, 12).interest_saved() == 0


def test_more_extra_never_costs_more_interest():
    interest = [Loan(1_600_000, 20, 0.1175, 12, extra_payment=e).total_interest()
                for e in [0, 100, 500, 1000, 5000, 20000]]
    assert interest == sorted(interest, reverse=True)


# ------------------------------------------------------------------ known values
def test_monthly_payment_matches_excel_pmt():
    # Excel: =PMT(0.1175/12, 240, -1600000)
    assert Loan(1_600_000, 20, 0.1175, 12).payment_size() == pytest.approx(17339.31, abs=0.01)


def test_extra_payment_known_values():
    loan = Loan(100_000, 10, 0.1, 12, extra_payment=2000)
    assert loan.number_of_payments() == 35
    assert loan.interest_saved() == pytest.approx(42961.78, abs=0.01)


# ------------------------------------------------------------------ edge cases
def test_zero_rate_spreads_the_loan_evenly():
    loan = Loan(120_000, 10, 0, 12)
    assert loan.payment_size() == pytest.approx(1000)
    assert loan.number_of_payments() == 120
    assert loan.total_interest() == 0


def test_extra_bigger_than_the_loan_pays_it_off_in_one_payment():
    assert Loan(100_000, 10, 0.1, 12, extra_payment=500_000).number_of_payments() == 1


def test_negative_extra_is_rejected():
    with pytest.raises(ValueError):
        Loan(100_000, 10, 0.1, 12, extra_payment=-1)
