"""Compound interest building blocks.

All rates are ANNUAL EFFECTIVE unless a name says otherwise.
Cash flows are assumed to fall at the END of each year (times 1, 2, ..., n).
"""


def accumulate(amount: float, rate: float, years: float = 1) -> float:
    """Value of `amount` after `years` at annual effective `rate`.

    >>> accumulate(1000, 0.05, 10)   # about 1628.89
    """
    annualInterest = (1+rate)
    totalInterest = annualInterest**years
    return(amount * totalInterest)

def discount(amount: float, rate: float, years: float = 1) -> float:
    """Present value of `amount` due in `years` time. Use v = 1 / (1 + rate)."""
    discountFactor = 1/(1+rate)
    totalDiscounting = discountFactor**years
    return(amount * totalDiscounting)


def pv(cash_flows: list[float], rate: float, times: list[float] | None=None) -> float:
    """PV of cash_flows[0] at time 1, cash_flows[1] at time 2, and so on.

    Reuse `discount` inside this function instead of repeating the formula.
    Added a times parameter so that user can specify cashflows with unique timings
    """
    if times is None:
        times = range(1, len(cash_flows)+1)
    
    if len(cash_flows) != len(times):
        raise ValueError("Each cashflow needs a corresponding time")
    pvCashflows = list()
    for cf, t in zip(cash_flows, times):
        pvCashflows.append(discount(cf, rate, t))

    return(sum(pvCashflows))



def effective_from_nominal(nominal: float, m: int) -> float:
    """Annual effective rate equal to a nominal rate convertible m times a year.

    i = (1 + i^(m) / m)^m - 1
    """
    return((1+nominal/m)**m-1)
