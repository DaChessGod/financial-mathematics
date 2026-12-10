def annuityDue(rate, term):
    if rate==0:
        return(term)
    else:
        return((1-(1+rate)**-term)/(rate))

print(annuityDue(0.05, 5))

class loan:
    def __init__(self, size: float, term: int, prime_rate: float, payments_per_year :int = 1):
        self.size = size
        self.term = term
        self.prime_rate = prime_rate
        self.payments_per_year = payments_per_year


    def payment_size():
        pass

    
