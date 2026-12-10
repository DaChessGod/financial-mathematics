def annuity_arrears(nominal_rate: float, number_of_years: int, payments_per_year: int):
    if nominal_rate==0:
        return(number_of_years )
    else:
        effectiveAnnualRate = (1+nominal_rate/payments_per_year)**payments_per_year-1
        return((1-(1+effectiveAnnualRate)**-number_of_years)/(nominal_rate))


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
            if payment_size >= self.principal_amount + self.principal_amount * self.nominal_rate/ self.payments_per_year:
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
            if (current_amount * (1+self.nominal_rate / self.payments_per_year)<= payment_size):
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


#Returns npv of the loan from the lender's side at a given rate PER PAYMENT PERIOD
    def npv(self, period_rate: float):
        """NPV to the lender: pay out the principal at time 0, receive each scheduled payment,
        all discounted at `period_rate` (per payment period, e.g. per month for a monthly loan)."""
        schedule = self.specified_schedule()
        total = -self.principal_amount
        for row in schedule:
            total = total + row["total payment"] / (1 + period_rate) ** row["time"]
        return(total)

#Returns annual effective irr of loan purchase
    def irr(self):
        """Annual effective IRR: the rate at which the PV of all payments equals the amount lent.

        Found by bisection on the per-period rate, then converted to an annual effective rate.
        """
        # At 0% the payments are worth their full face value, which is at least the principal,
        # so NPV(0) >= 0. Raise the upper rate until NPV turns negative: the IRR is in between.
        low = 0.0
        high = 1.0
        while self.npv(high) > 0:
            high = high * 2 #Larger interest rate decreases NPV, so 
                        #we expected high*2 to decrease NPV. So we keep
                        #increasing high until NPV turns negative          

        # Bisection: halve the interval, keeping the half where NPV changes sign.
        for i in range(200):
            middle = (low + high) / 2
            if self.npv(middle) > 0:
                low = middle
            else:
                high = middle
            if high - low < 1e-12:
                break

        period_rate = (low + high) / 2
        return((1 + period_rate) ** self.payments_per_year - 1)

    def total_interest(self):
        schedule = self.specified_schedule()
        total_interest = 0
        for i in range(0, len(schedule)):
            total_interest += schedule[i]["interest_paid"]
        return(total_interest)


    def interest_saved(self):
        standard_loan = Loan(self.principal_amount, self.number_of_years, self.nominal_rate, self.payments_per_year,0)
        return(standard_loan.total_interest() - self.total_interest())
    


        













        





    

    
