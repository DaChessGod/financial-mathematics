# AI log

I used Claude Code throughout this project. The split I went for: I wrote the finance and the
core `Loan` logic myself (payments, the amortisation schedule, extra payments, interest saved), and
used Claude to check my code, explain Python I didn't know yet, and build the Streamlit GUI on top of
my class. The GUI is outside what I can write quickly myself, so I directed it and checked the output
rather than writing it line by line.

---

## 1. Python basics in the course exercises
Asked: what `raise NotImplementedError`, `>>>` in docstrings and `@property` do, and where my code goes.
Got: explanations of exceptions, doctests and properties, with how they apply in the exercise files.
Kept / changed / rejected: kept. No code was written for me here, only explained.
How I checked it: wrote the functions myself and ran them; the course tests for `interest.py` pass (11/11).

## 2. Checking my `interest.py` functions
Asked: "check my functions".
Got: `^` in `effective_from_nominal` is XOR in Python, not a power (crashed); my extra `times`
parameter in `pv` broke the exercise's `pv(cash_flows, rate)` signature.
Kept / changed / rejected: fixed `^` → `**`. I wanted to keep `times` because it's more flexible, so
instead of removing it I made it optional at the end (`times=None`), which keeps both call styles working.
Then fixed a bug I'd introduced: the default times started at 0 instead of 1 (gave 285.94 instead of 272.32).
How I checked it: Claude ran both call styles; the course tests pass with my version of `pv`.

## 3. Course tests (exercises 2c and 3d)
Asked: Claude to write the placeholder tests for me.
Got: tests for zero rates, ä = (1+i)a, loan repayment, schedule properties and known values.
Kept / changed / rejected: kept.
How I checked it: all 29 course tests pass. The "Excel" values (e.g. a R1.5m home loan) were worked out
by Claude in Python by summing discounted payments, not in Excel. That is an independent check of my
code, but it isn't an Excel check.

## 4. Debugging my `Loan` schedule for the mini project
Asked: "anything wrong so far?" / "how about now?" over several rounds.
Got: a list of bugs each round: missing brackets and commas, `{time = i}` instead of `{"time": i}`,
`i =+1` (always 1, so the loop never ended), using a dict key as a variable, the final row's principal,
no `return`, a hyphen in the filename stopping imports.
Kept / changed / rejected: I fixed these myself rather than having them rewritten, so the schedule logic
is mine.
How I checked it: Claude ran each version; final check was 120 payments for R100k/10%/10y monthly,
ending at 0, principal adding up to the loan.

## 5. Edge cases — where the AI was wrong
Asked: Claude to run my schedule on edge cases.
Got: two real bugs: a payment of exactly principal + one month's interest gave an extra empty row (`>`
should be `>=`), and a 0% rate gave a payment of 8.33 over 144 months instead of 100 over 12.
Kept / changed / rejected: fixed both myself (`>=`; my 0% branch returned months instead of years).
**The 0% one matters:** earlier Claude had told me my 0% case was correct without running it. It was
only caught when it actually ran the case.
How I checked it: 0% → loan ÷ number of payments; exact payment → 1 row.

## 6. Extra payments as part of the loan
Asked: whether to store the payment size on the `Loan`, then to adjust my code for it.
Got: a suggestion to store the *extra* (default 0) rather than the total, so nothing goes stale when the
rate changes; Claude added `extra_payment`, an `actual_payment` property, and moved my payment checks so
they also run for the default payment (otherwise a huge extra would have skipped my pay-off-at-once path).
Kept / changed / rejected: kept. Later asked to remove the now-redundant payment parameter.
How I checked it: extra = 0 gives an identical schedule; R2,000 extra on the test loan pays off in 35 months.

## 7. IRR and NPV — features I removed
Asked: Claude to write an `irr()` method (it used bisection on an NPV function) and then to split NPV out.
Got: working code, plus a warning that the IRR of this loan always equals its own effective rate.
Kept / changed / rejected: **rejected both, later.** When the comparison pages showed the same IRR for
every loan amount I realised it added nothing, removed it, tried NPV instead, and dropped that too once
it was clear it would be 0 at the loan's own rate. Running it also found a real bug: weekly loans
(1,040 payments) overflowed (`(1+r)^1040` too big), fixed by multiplying by `(1+r)^-t`.
How I checked it: IRR matched the effective rate to 10 decimal places for every case, which is exactly
why it was pointless.

## 8. The Streamlit GUI
Asked: a page where users enter their loan, then: payment frequency, extra payment as a % of the
instalment (so frequencies compare fairly), and comparison pages for loan amount (±10/20%), interest rate
(±0.5/1/2 points), term (10–30 years) and payment frequency.
Got: `app.py`, written by Claude, using only my `Loan` class for the numbers.
Kept / changed / rejected: kept, after a lot of direction from screenshots:
- The comparison grid of 5–7 small charts was overwhelming → one combined chart + table + details for one scenario.
- Lines in one blue were hard to tell apart → blue below my loan, red above, mine in black/white.
- Dark mode: hover line invisible and caption said "dark line" for a white line → fixed.
- Frequency page lines sat on top of each other → cumulative interest chart + headline figures instead.
How I checked it: looked at every page in the browser; Claude ran each page headlessly across frequencies,
0% rates and 0% extra; spot-checked the 1%-extra result (30 → 27y8m) against a closed-form formula.

## 9. Suggestions I rejected
- **Outcome dot charts** (payoff time / total interest per scenario): didn't like them, removed.
- **Fixed total payment on the rate page:** everyone paying the same instalment at different rates seemed
  wrong to me; went back to extra as a % of each rate's own instalment.
- **Claude's explanation was wrong:** it said the % extra caused higher rates to pay off sooner. Switching
  to a fixed rand extra didn't change the order, and the real reason is that each rate gets its own
  20-year instalment and extra rands save more interest at higher rates.
- **"Excel is slower for this"** — I pushed back that Excel handles inputs and from-scratch builds fine;
  Claude agreed it had overstated it and that Excel is often the better tool for a single calculator.

## 10. Decisions against AI advice
- Claude repeatedly recommended writing tests for the mini project. I chose to focus on functionality, so
  there are no tests for `home_loan_calculator.py`. Several bugs above (0% rate, exact payment, recursion,
  overflow) were only found by running cases by hand, so this is a real gap.
- I chose to keep the mini project self-contained in `Mini_project/` and write it from scratch instead of
  reusing the course's `finmaths` package.

## 11. This log
Asked: Claude to write this log from our conversation.
Got: this file.
Kept / changed / rejected: kept; I read it through to make sure it matches what happened.
How I checked it: compared it against the session and my commits.
