"""finmaths: hand-written financial maths, checked by tests.

This file makes the `finmaths` folder a *package*, so you can write
    from finmaths.interest import accumulate
from anywhere in the project. It can be empty. The lines below re-export the
most used functions, so `from finmaths import accumulate` also works.
"""
from .interest import accumulate, discount, pv, effective_from_nominal
from .annuities import annuity_immediate, annuity_due, annuity_pv, loan_payment
from .loans import Loan
