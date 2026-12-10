"""Tests for finmaths.loans.Loan. Exercise 3d: you write all of these.

Use this loan for the known-value tests (all figures from Excel):
    R100,000 at 10% over 5 years
    payment           =PMT(0.1,5,-100000)            -> 26,379.75
    year-1 interest   10,000.00
    year-1 principal  16,379.75
    balance after 2y  =PV(0.1,3,-26379.75)           -> 65,602.53
    total interest    31,898.74
"""
import pytest

from finmaths.loans import Loan


@pytest.fixture
def loan():
    # A fixture is a reusable test input: any test with a `loan` argument gets this object.
    return Loan(100_000, 0.10, 5)


def test_payment(loan):
    # Excel: =PMT(0.1,5,-100000)
    assert loan.payment == pytest.approx(26379.75, abs=0.01)


def test_first_row_of_schedule(loan):
    """Check year, opening, interest and principal of the first row."""
    first = loan.schedule()[0]
    assert first["year"] == 1
    assert first["opening"] == pytest.approx(100_000)
    assert first["interest"] == pytest.approx(10_000)
    assert first["principal"] == pytest.approx(16379.75, abs=0.01)


def test_schedule_has_one_row_per_year(loan):
    schedule = loan.schedule()
    assert len(schedule) == loan.n_years
    assert [row["year"] for row in schedule] == [1, 2, 3, 4, 5]


def test_final_closing_balance_is_zero(loan):
    """Floating point won't give exactly 0. Use pytest.approx(0, abs=1e-6)."""
    assert loan.schedule()[-1]["closing"] == pytest.approx(0, abs=1e-6)


def test_principal_repaid_adds_up_to_loan(loan):
    total_principal = sum(row["principal"] for row in loan.schedule())
    assert total_principal == pytest.approx(loan.principal)


def test_retrospective_matches_prospective(loan):
    """For every year t, schedule()[t-1]['closing'] should equal balance(t)."""
    schedule = loan.schedule()
    for t in range(1, loan.n_years + 1):
        assert schedule[t - 1]["closing"] == pytest.approx(loan.balance(t), abs=1e-6)
    # Excel: =PV(0.1,3,-26379.75)
    assert loan.balance(2) == pytest.approx(65602.53, abs=0.01)


def test_total_interest(loan):
    assert loan.total_interest() == pytest.approx(31898.74, abs=0.01)
    # Cross-check: interest = everything paid minus what was borrowed
    assert loan.total_interest() == pytest.approx(loan.n_years * loan.payment - loan.principal)


def test_your_own_home_loan():
    """Pick a realistic SA home loan (e.g. R1.5m, 11.75%, 20 years, ANNUAL payments).
    Work out the payment and the balance after 5 years in Excel, write the formulas
    in a comment, and check both here."""
    # R1,500,000 at 11.75% over 20 years, annual payments in arrears
    # Payment (cell B1):  =PMT(0.1175, 20, -1500000)        -> 197,679.44
    # Balance after 5y:   =PV(0.1175, 15, -B1)              -> 1,364,536.69
    # (Use the cell, not the rounded 197,679.44: that gives 1,364,536.67.)
    home = Loan(1_500_000, 0.1175, 20)
    assert home.payment == pytest.approx(197679.44, abs=0.01)
    assert home.balance(5) == pytest.approx(1364536.69, abs=0.01)
