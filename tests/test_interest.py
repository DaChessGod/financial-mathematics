"""Tests for finmaths.interest. These are complete: read them, then make them pass.

Expected values were worked out independently of the code (by hand or in Excel),
which is the whole point: a test that copies the code's own formula proves nothing.
"""
import pytest

from finmaths.interest import accumulate, discount, pv, effective_from_nominal


def test_accumulate_known_value():
    # Excel: =1000*(1.05)^10
    assert accumulate(1000, 0.05, 10) == pytest.approx(1628.894627)


def test_accumulate_default_is_one_year():
    assert accumulate(1000, 0.05) == pytest.approx(1050)


def test_accumulate_zero_years_returns_amount():
    assert accumulate(1234.56, 0.08, 0) == pytest.approx(1234.56)


def test_discount_known_value():
    # Excel: =1000/(1.05)^10
    assert discount(1000, 0.05, 10) == pytest.approx(613.913254)


def test_discount_undoes_accumulate():
    # A property that must hold for ANY inputs, not just one known value.
    assert discount(accumulate(500, 0.07, 6), 0.07, 6) == pytest.approx(500)


def test_pv_three_year_bond():
    # 5% coupon bond, face 1000, priced at 5%: must be at par. Excel: =PV(0.05,3,-50,-1000)
    assert pv([50, 50, 1050], 0.05) == pytest.approx(1000)


def test_pv_matches_excel_npv():
    # Excel: =NPV(0.08, 100, 200, 300)
    assert pv([100, 200, 300], 0.08) == pytest.approx(502.210151)


def test_pv_of_empty_list_is_zero():
    assert pv([], 0.05) == 0


@pytest.mark.parametrize(
    "nominal, m, expected",
    [
        (0.12, 12, 0.126825),   # 12% compounded monthly
        (0.10, 2, 0.1025),      # 10% compounded half-yearly
        (0.08, 1, 0.08),        # m = 1: nominal IS effective
    ],
)
def test_effective_from_nominal(nominal, m, expected):
    # parametrize runs this one test three times, once per row above.
    assert effective_from_nominal(nominal, m) == pytest.approx(expected, abs=1e-6)
