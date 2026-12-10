"""Tests for finmaths.annuities. The first few are written for you.
Exercise 2c: replace each pytest.skip(...) with a real test.
"""
import pytest

from finmaths.annuities import annuity_immediate, annuity_due, annuity_pv, loan_payment


def test_annuity_immediate_matches_excel():
    # Excel: =PV(0.08, 10, -1)
    assert annuity_immediate(10, 0.08) == pytest.approx(6.710081)


def test_annuity_due_matches_excel():
    # Excel: =PV(0.08, 10, -1, 0, 1)
    assert annuity_due(10, 0.08) == pytest.approx(7.246888)


def test_loan_payment_matches_excel_pmt():
    # Excel: =PMT(0.10, 5, -100000)
    assert loan_payment(100_000, 5, 0.10) == pytest.approx(26379.75, abs=0.01)


# ---------------------------------------------------------------- your tests
def test_zero_interest_rate():
    """At rate 0, a_n and ä_n should both equal n. Check both for n = 7."""
    assert annuity_immediate(7, 0) == 7
    assert annuity_due(7, 0) == 7


@pytest.mark.parametrize("n, rate", [(1, 0.05), (10, 0.08), (25, 0.03), (40, 0.12)])
def test_due_equals_immediate_times_one_plus_i(n, rate):
    """ä_n = (1 + i) a_n. Check it for a few (n, rate) pairs using @pytest.mark.parametrize."""
    assert annuity_due(n, rate) == pytest.approx((1 + rate) * annuity_immediate(n, rate))


def test_annuity_pv_due_flag():
    """annuity_pv(payment, n, rate, due=True) should match an Excel =PV(...) value
    YOU work out in Excel (pick your own numbers and write the Excel formula in a comment)."""
    # Excel: =PV(0.05, 20, -1000, 0, 1)
    assert annuity_pv(1000, 20, 0.05, due=True) == pytest.approx(13085.32, abs=0.01)


def test_payment_repays_the_loan():
    """The PV of n loan payments, at the loan rate, must equal the principal.
    Use annuity_pv to check loan_payment."""
    principal, n, rate = 250_000, 25, 0.06
    payment = loan_payment(principal, n, rate)
    assert annuity_pv(payment, n, rate) == pytest.approx(principal)
