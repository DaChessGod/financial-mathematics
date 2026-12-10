"""Annuities-certain and level loan payments.

Notation: a_n = annuity-immediate (payments at the END of years 1..n),
          ä_n = annuity-due (payments at the START of years 1..n).
"""
from .interest import discount   # the dot means "from this same package"


def annuity_immediate(n: int, rate: float) -> float:
    """a_n at annual effective `rate`: PV of 1 paid at the end of each of n years.

    Closed form (1 - v^n) / i. Watch out: what happens when rate == 0?
    The answer should then simply be n.
    """
    if rate ==0:
        return(n)
    else:
        discountFactor = 1/(1+rate)
        return((1-discountFactor**n)/(rate))


def annuity_due(n: int, rate: float) -> float:
    """ä_n: PV of 1 paid at the START of each of n years."""
    if rate ==0:
        return(n)
    else:
        discountFactor = 1/(1+rate)
        return((1-discountFactor**n)/(1-discountFactor))
    


def annuity_pv(payment: float, n: int, rate: float, due: bool = False) -> float:
    """PV of a level `payment` for n years. due=True means payments in advance.

    This is the same as Excel's =PV(rate, n, -payment, 0, type) with type = 1 if due.
    """
    if due == True:
        return(payment * annuity_due(n, rate))
    else:
        return(payment * annuity_immediate(n, rate))

def loan_payment(principal: float, n: int, rate: float) -> float:
    """Level annual payment (in arrears) that repays `principal` over n years.

    Same as Excel's =PMT(rate, n, -principal).
    """
    if n<=0:
        raise ValueError("n needs to be strictly positive")
    return(principal / annuity_immediate(n, rate))
