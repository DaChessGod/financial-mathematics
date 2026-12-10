# Home loan calculator (mini project)

A calculator for South African home loans. Enter a loan and see the instalment, how much sooner extra
payments pay it off, how much interest they save, and the full repayment schedule. Four comparison
pages show what changes with a different loan amount, interest rate, term or payment frequency.

- `home_loan_calculator.py`: the `Loan` class with all the maths (payments, schedule, extra payments,
  interest saved).
- `app.py`: the Streamlit web page. It only displays results from `Loan`.
- `AI_LOG.md`: how AI was used in this project.

**Design choice:** I wrote a new `Loan` class in this folder instead of extending the course's
`finmaths.loans.Loan`, because I wanted to build the whole project myself from scratch, with monthly
(or any) payment frequency and extra payments designed in from the start.

## How to run it

From the `day2_finmaths` folder, with the virtual environment active:

```
pip install -r requirements.txt
cd Mini_project
streamlit run app.py
```

The page opens in your browser at http://localhost:8501. To stop it, close the browser tab and press
**Ctrl+C** in the terminal.

Use the sidebar to enter:

- the loan amount
- the interest rate (% per year)
- the term (years)
- the payment frequency
- an extra payment as a % of the standard instalment

The buttons at the top open the comparison pages.

## Example output

R1,600,000 at 11.75% over 20 years, monthly payments, 10% extra (the default inputs):

| | |
|---|---|
| Standard instalment | R17,339.31 |
| You pay each month (10% extra) | R19,073.24 |
| Paid off in | 14 yr 9 mo (5 yr 3 mo sooner), 177 payments |
| Total interest | R1,771,837.09 |
| Interest saved | R789,598.03 |
| Repaid per R1 borrowed | R2.11 (R2.60 without the extra payment) |
| Interest saved per R1 extra | R2.59 |

First and last rows of the repayment schedule:

| Payment no. | Opening balance | Interest | Principal | Payment | Closing balance |
|---|---|---|---|---|---|
| 1 | 1,600,000.00 | 15,666.67 | 3,406.58 | 19,073.24 | 1,596,593.42 |
| 2 | 1,596,593.42 | 15,633.31 | 3,439.93 | 19,073.24 | 1,593,153.49 |
| … | | | | | |
| 176 | 33,545.93 | 328.47 | 18,744.77 | 19,073.24 | 14,801.16 |
| 177 | 14,801.16 | 144.93 | 14,801.16 | 14,946.09 | 0.00 |

The last payment is smaller because only the remaining balance and its interest are left.

## Limitations

**Main limitation: interest is always compounded at the payment frequency.** The rate entered is
treated as a nominal rate compounded as often as payments are made, e.g. 11.75% with quarterly payments
is charged as 11.75% compounded quarterly. Real South African bonds are quoted compounded monthly
whatever the payment frequency, so for non-monthly payments the calculator charges a slightly different
effective rate than a bank would. (The payment frequency comparison page avoids this by converting every
frequency to the same effective annual rate.)

Other simplifications:

- **No bank fees.** Initiation and monthly service fees are left out, so the real cost of a loan is
  understated.
- **Fixed interest rate.** The rate stays the same for the whole term, while prime moves several times
  over 20 years. The interest rate comparison page shows the effect of a different rate, but not a change
  partway through.
- **Payments at the end of each period** (in arrears), and no once-off lump-sum payments.
- **No automated tests** for `home_loan_calculator.py`. The results were checked by running cases by hand
  and against independent formulas (see `AI_LOG.md`).
