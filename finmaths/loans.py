"""A level-payment loan and its amortisation schedule.

This is a CLASS: a bundle of data (principal, rate, term) plus functions
(methods) that work on that data. You'll see this pattern all over the code
Claude writes for you, so the point here is to get comfortable reading it.
"""
from .annuities import annuity_immediate, loan_payment


class Loan:
    """A loan repaid by level annual payments at the end of each year."""

    def __init__(self, principal: float, rate: float, n_years: int):
        # __init__ runs when you write Loan(100_000, 0.10, 5).
        # `self` is the particular loan being created; we store its data on it.
        self.principal = principal
        self.rate = rate
        self.n_years = n_years

    def __repr__(self) -> str:
        # What Python shows when you print the object or look at it in a notebook.
        return f"Loan(principal={self.principal}, rate={self.rate}, n_years={self.n_years})"

    @property
    def payment(self) -> float:
        """Level annual payment. A @property is used like data: loan.payment (no brackets)."""
        return(loan_payment(self.principal, self.n_years, self.rate))

    def balance(self, payment_number: int) -> float:
        """Outstanding balance just after the payment at time t (t = 0 .. n_years).

        Use the PROSPECTIVE method: PV of the remaining payments.
        """
        num_remaining_payments = self.n_years-payment_number
        return(annuity_immediate(num_remaining_payments, self.rate) * self.payment)


    def schedule(self) -> list[dict]:
        """One dict per year, with keys:
            "year", "opening", "interest", "principal", "payment", "closing"
        where interest = opening * rate, principal = payment - interest,
        closing = opening - principal.

        Build it with a loop that carries the balance forward year by year
        (the RETROSPECTIVE way), so it is independent of `balance()` above.
        That lets a test check one method against the other.
        """
        schedule = list()
        current_balance = self.principal
        payment = self.payment
        for i in range(1,self.n_years +1):
            interest = current_balance*self.rate
            
            schedule.append({"year" : i,
                             "opening" : current_balance,
                             "interest" : interest ,
                             "principal" : payment-interest,
                             "payment" : payment,
                             "closing": current_balance-payment + interest
                            })
            current_balance = schedule[i-1]["closing"]

        return(schedule)



    def total_interest(self) -> float:
        """Total interest paid over the life of the loan."""
        total_interest = 0
        schedule = self.schedule()
        for i in range(0, len(schedule)):
            total_interest = total_interest+ schedule[i]["interest"]
        return(total_interest)


toetsloan = Loan(100000, 0.05, 20)
print(f"payment = {toetsloan.payment}")
print(f"total interest = {toetsloan.total_interest()}")
print(f"Schedule:  {toetsloan.schedule()}")