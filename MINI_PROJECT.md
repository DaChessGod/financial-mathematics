# Thursday mini project: a home-loan calculator

Do this **after** Exercises 1 to 4 in README.md (about 1.5 to 2.5 hours). It's deliberately
open-ended: the brief says *what*, you decide *how*.

## The brief
Real SA home loans are paid **monthly** at a nominal rate compounded monthly, and people
want to know what happens if they pay extra. Extend your `finmaths` project so someone can
answer questions like:

> "R1.6m bond, prime 11.75% compounded monthly, 20 years. What's my monthly instalment?
> If I pay R2,000 extra every month, how much sooner am I done, and how much interest do I save?"

### Must have
1. **Monthly payments.** Either extend `Loan` (e.g. a `payments_per_year` argument) or write a
   new class/module. Your choice; write one sentence in your README saying why you chose it.
2. **Extra repayments.** A schedule with a fixed extra amount per payment, which stops when the
   balance hits zero (the last payment will be smaller). Report: new term, interest saved.
3. **A script** you run from PowerShell, e.g.
   `python home_loan.py 1600000 0.1175 20 --extra 2000` (plain `sys.argv` is fine; `argparse`
   is a bonus, ask Claude about it if you want).
4. **At least 6 new tests**, including:
   - at least 2 **known values** from Excel (e.g. `=PMT(0.1175/12, 240, -1600000)`), formula in a comment
   - at least 2 **properties** (e.g. extra = 0 gives the same schedule as before; more extra never
     increases total interest; final balance is 0)
   - at least 1 **edge case** you thought of yourself (what should happen if the extra payment is
     bigger than the balance? or a 0% rate?)
5. **Git:** at least 3 commits with messages that say what changed, pushed to your GitHub repo.
6. **README section** (in `README.md` or a new `NOTES.md`): how to run it, one example output,
   and one limitation of your model.

### Pick at least one extension
- **Rate change:** prime moves from 11.75% to 11.25% after year 2; recalculate the instalment.
- **Affordability:** given a monthly budget, find the largest loan you can afford (reuse an annuity function, no loops needed).
- **Lump sum:** a once-off R50,000 payment in month 36; compare "reduce term" vs "reduce instalment".
- **CSV export:** write the schedule to `schedule.csv` and open it in Excel to cross-check (the `csv` module from the standard library is enough).
- Your own idea of similar size: tell me what it is in the log.

## Using Claude (allowed, and part of what's being judged)
You may use me or Claude Code while doing this. That's realistic: it's how you'll build the
real projects. What matters is that **you** stay in charge and **you** check the numbers.
Keep a file **`AI_LOG.md`** with a short entry each time you use AI help:

```
## 1. <what you were stuck on>
Asked: <your prompt, roughly>
Got: <what came back, one line>
Kept / changed / rejected: <and why>
How I checked it: <test, Excel, hand calculation, reading it line by line...>
```
Using no AI at all is fine too; just say so in the log. A log that shows you caught one wrong
or unsuitable suggestion scores higher than one where everything was accepted.

## How I'll judge it (out of 100)
| Area | Points | What earns them |
|---|---|---|
| Correctness | 30 | Numbers match Excel/independent checks; edge cases behave sensibly |
| Tests | 20 | Known values + properties + edge case; tests would actually catch a bug |
| Code quality and readability | 15 | Reuses your functions, sensible names, docstrings, no copy-paste formulas |
| Directing and checking AI | 20 | Clear asks, you verified the output, you can explain every line you kept |
| Project hygiene | 15 | Runs from a fresh clone with `pip install -r requirements.txt`; commits; README |

As part of the review I'll ask you **3 short questions about your own code** (e.g. "what does
this line do?" or "what breaks if I change this?"). Answering them without looking it up
counts towards the AI score.

## Submitting
Send me: the GitHub link (or the files), `pytest -v` output, the output of one script run,
and `AI_LOG.md`. I'll score it, give feedback, and tune Friday's project to what you show
needs work.
