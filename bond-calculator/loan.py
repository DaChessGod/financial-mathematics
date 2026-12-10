def annuity_arrears(nominal_rate: float, number_of_years: int, payments_per_year: int):
    if nominal_rate==0:
        return(number_of_years )
    else:
        effectiveAnnualRate = (1+nominal_rate/payments_per_year)**payments_per_year-1
        return((1-(1+effectiveAnnualRate)**-number_of_years)/(nominal_rate))


# Rand amounts closer than half a cent are treated as equal. This absorbs floating point error, which
# grows with the number of payments (e.g. ~1e-7 rand on a 10-year weekly loan of R1m).
ROUNDING_TOLERANCE = 0.005


class Loan:
    def __init__(self, principal_amount: float, number_of_years: int, nominal_rate: float, payments_per_year :int = 1,
                 extra_payment: float = 0):
        if extra_payment < 0:
            raise ValueError("The extra payment can't be negative")
        self.principal_amount = principal_amount
        self.number_of_years = number_of_years
        self.nominal_rate = nominal_rate
        self.payments_per_year = payments_per_year
        self.extra_payment = extra_payment


    def payment_size(self):
        return(self.principal_amount / (self.payments_per_year *
                                   annuity_arrears(self.nominal_rate, self.number_of_years,
                                                    self.payments_per_year)))

    @property
    def actual_payment(self):
        """What the borrower really pays each period: the standard instalment plus any extra."""
        return(self.payment_size() + self.extra_payment)

    def specified_schedule(self):
        payment_size = self.actual_payment

        if payment_size <= self.principal_amount * self.nominal_rate/ self.payments_per_year:
            raise ValueError("The payment is too small to cover the interest, and hence will not repay the loan")
        else:
            schedule = list()
            if payment_size + ROUNDING_TOLERANCE >= self.principal_amount + self.principal_amount * self.nominal_rate/ self.payments_per_year:
                interest_paid = self.principal_amount * self.nominal_rate/ self.payments_per_year
                schedule.append({
                    "time" :1,
                    "opening_amount": self.principal_amount,
                    "interest_paid" :interest_paid ,
                    "principal_paid" : self.principal_amount,
                    "total payment": self.principal_amount+interest_paid,
                    "closing_amount" : 0
                })
                return(schedule)

        flag = False
        current_amount = self.principal_amount
        schedule = list()
        i = 0
        while (flag!= True):
            i += 1 
            interest_paid = current_amount * (self.nominal_rate / self.payments_per_year)
            schedule.append({
                "time" :i,
                "opening_amount": current_amount,
                "interest_paid" : interest_paid,
                "principal_paid" : payment_size - interest_paid,
                "total payment": payment_size,
                "closing_amount" : current_amount + interest_paid - payment_size
            })
            current_amount = schedule[i-1]["closing_amount"]
            # The tolerance matters: for a standard loan the last full balance plus interest should equal the
            # payment exactly, but floating point can leave it a fraction of a cent above. Without the
            # tolerance the loop then makes one more full payment and adds an extra R0.00 row.
            if (current_amount * (1+self.nominal_rate / self.payments_per_year) <= payment_size + ROUNDING_TOLERANCE):
                flag = True
        i +=1
        interest_paid = current_amount * (self.nominal_rate / self.payments_per_year)
        schedule.append({
            "time": i,
            "opening_amount": current_amount,
            "interest_paid": interest_paid,
            "principal_paid": current_amount ,
            "total payment": current_amount + interest_paid,
            "closing_amount": 0
                          })
        return(schedule)

#Calculates the number of payments to pay off the loan at its actual payment (standard + extra)
    def number_of_payments(self): 
        schedule = self.specified_schedule()
        return(len(schedule))


    def total_interest(self):
        schedule = self.specified_schedule()
        total_interest = 0
        for i in range(0, len(schedule)):
            total_interest += schedule[i]["interest_paid"]
        return(total_interest)


    def interest_saved(self):
        standard_loan = Loan(self.principal_amount, self.number_of_years, self.nominal_rate, self.payments_per_year,0)
        return(standard_loan.total_interest() - self.total_interest())

#Total of all payments made over the life of the loan (loan amount + all interest)
    def total_repaid(self):
        return(self.principal_amount + self.total_interest())

#For every R1 borrowed, how many rand are paid back in total (e.g. 2.60 = R1 of loan + R1.60 interest)
    def repaid_per_rand_borrowed(self):
        return(self.total_repaid() / self.principal_amount)

#Total paid above the standard instalment. The final payment can be smaller than the standard
#instalment, so only the part of each payment above the standard instalment counts as extra.
    def total_extra_paid(self):
        standard = self.payment_size()
        total_extra = 0
        for row in self.specified_schedule():
            total_extra += max(row["total payment"] - standard, 0)
        return(total_extra)

#Interest saved for every R1 of extra payments (None when there is no extra payment)
    def interest_saved_per_rand_extra(self):
        extra_paid = self.total_extra_paid()
        if extra_paid == 0:
            return(None)
        return(self.interest_saved() / extra_paid)
    

        













        





    

    
