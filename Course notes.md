# Day 2 (Thu): your first real project — `finmaths` + pytest + git

Today you build a small package the way real projects are laid out, the same shape as
your financial-dashboard prototype. By tonight you'll have hand-written fin maths,
tests that check it against Excel, and the whole thing pushed to GitHub.

**Time:** ~1 h reading and watching, ~3 h exercises. Each topic has a short video (▶): watch it first, then read the section and try the code in a terminal.

```
day2_finmaths/
  finmaths/              the package (your maths lives here)
    __init__.py          marks the folder as a package
    interest.py          accumulate, discount, pv, effective_from_nominal
    annuities.py         annuity_immediate, annuity_due, annuity_pv, loan_payment
    loans.py             class Loan: payment, balance, schedule, total_interest
  tests/                 one test file per module
  loan_report.py         a script you run from PowerShell
  requirements.txt       what pip must install
  .gitignore             what git must NOT track
```

---

## Part A: concepts (read, then try things in the terminal)

### 1. Modules, packages and imports
▶ **Watch:** [Corey Schafer: Import Modules and Exploring the Standard Library](https://www.youtube.com/watch?v=CqvZ3vGoGs0) (about 20 min; the first half is enough)

- A **module** is any `.py` file. A **package** is a folder of modules with an `__init__.py`.
- `from finmaths.interest import accumulate` = "open `finmaths/interest.py`, take `accumulate`".
- `import numpy as np` imports the whole module under a short name; you then write `np.exp(...)`.
- Inside a package, `from .interest import discount` (leading dot) means "from this same package".
  You'll see this in Claude's code constantly, e.g. `from . import config` in `findash/data.py`.
- R pointer: closer to `library()` for a package than `source()`, but names stay namespaced
  (`np.exp`), like `stats::rnorm`.

Python finds `finmaths` because you run commands **from the project folder**. If you get
`ModuleNotFoundError: No module named 'finmaths'`, you're almost always in the wrong folder.

### 2. Reading a function signature
▶ **Watch:** [Python Tutorial: Type Hints](https://www.youtube.com/watch?v=RwH2UzC2rIo) (just the first 10 min, the basic annotations). Optional refresher on functions and defaults: [Corey Schafer: Functions](https://www.youtube.com/watch?v=9Os0o3wzS_I)

```python
def annuity_pv(payment: float, n: int, rate: float, due: bool = False) -> float:
    """Docstring: what it does."""
```
- `payment: float` is a **type hint**: documentation only, Python doesn't enforce it.
- `due: bool = False` has a **default**, so it can be left out.
- `-> float` says what comes back.
- `raise NotImplementedError(...)` is a placeholder that crashes on purpose. Replace it.

### 3. Classes in five minutes
▶ **Watch:** [Corey Schafer: OOP Tutorial 1, Classes and Instances](https://www.youtube.com/watch?v=ZDa-Z5JzLYM) (about 15 min, the best intro to `self` and `__init__`)

```python
loan = Loan(100_000, 0.10, 5)   # calls Loan.__init__ ; `self` is this loan
loan.principal                  # data stored on the object (an "attribute")
loan.payment                    # a @property: computed, but used like data (no brackets)
loan.schedule()                 # a method: a function attached to the object
```
Every method's first parameter is `self`, and inside it you reach the object's data as
`self.rate`. That's all you need to read the `Vasicek` and `CIR` classes in the prototype.
(`@dataclass` there is a shortcut that writes `__init__` for you.)

### 4. pytest
▶ **Watch:** [Learn Pytest in 5 Minutes](https://www.youtube.com/watch?v=5rDQdLT8ZPE), then try `python -m pytest -v` yourself in Part B

A test is any function named `test_...` in a file named `test_...py`, containing `assert`.
```python
def test_accumulate_known_value():
    assert accumulate(1000, 0.05, 10) == pytest.approx(1628.894627)
```
- **Never compare floats with `==`** alone. `pytest.approx(x)` allows a tiny relative error
  (1e-6 by default); `pytest.approx(x, abs=0.01)` allows ±1 cent.
- `@pytest.mark.parametrize` runs one test over several rows of inputs.
- A **fixture** (`@pytest.fixture`) builds a reusable input; tests ask for it by argument name.
- `pytest.raises(ValueError)` checks that bad input raises an error.
- Good actuarial tests: **known values** (from Excel or a textbook) and **properties**
  that must always hold (balance ends at 0, discount undoes accumulate, PV of payments = loan).

Commands (run from the project folder with the venv active):
```powershell
python -m pytest              # everything
python -m pytest -v           # one line per test
python -m pytest tests/test_interest.py          # one file
python -m pytest -k annuity   # tests with "annuity" in the name
python -m pytest -x           # stop at the first failure
```
Read failures bottom-up: the last lines show the `assert` that failed and both values.
R pointer: this is `testthat`; `expect_equal(x, y, tolerance=)` ≈ `assert x == pytest.approx(y)`.

### 5. Scripts and `if __name__ == "__main__":`
▶ **Watch:** [Corey Schafer: if \_\_name\_\_ == '\_\_main\_\_'](https://www.youtube.com/watch?v=sugvnHA7ElY) (about 8 min)

`python loan_report.py 250000 0.11 20` runs the file top to bottom; `sys.argv` holds the
words after the file name. The `if __name__ == "__main__":` block runs only when the file
is run directly, not when imported. Streamlit's `app.py` is the same idea with a UI.

---

## Part B: setup (15 min)
▶ **Watch:** [Corey Schafer: venv on Windows](https://www.youtube.com/watch?v=APOPm01BVrk) (about 10 min, PowerShell like yours)


In PowerShell:
```powershell
cd $HOME\Documents\python-course\day2_finmaths
python -m venv .venv
.venv\Scripts\Activate.ps1          # prompt now starts with (.venv)
pip install -r requirements.txt
python -m pytest                    # expect lots of FAILED (NotImplementedError) and some skipped
```
In VS Code: **File → Open Folder → day2_finmaths**, then Ctrl+Shift+P → *Python: Select
Interpreter* → the `.venv` in this folder. Open the **Testing** panel (flask icon) to run tests by clicking.

---

## Part C: exercises

Work in order. Each exercise is done when its tests pass. **Don't change the given tests**
to make them pass; if you think a test is wrong, note why and we'll discuss it.

### Exercise 1: `interest.py` (~30 min)
- **1a.** `accumulate` and `discount`.
- **1b.** `pv`, reusing `discount` (hint: `enumerate(cash_flows, start=1)` gives `(t, cf)` pairs).
- **1c.** `effective_from_nominal`.
- Done when `python -m pytest tests/test_interest.py` is all green.
- Then answer in a comment at the top of the test file: why is
  `test_discount_undoes_accumulate` useful even though it has no "known" answer?

### Exercise 2: `annuities.py` (~50 min)
- **2a.** `annuity_immediate` (handle `rate == 0`) and `annuity_due` (reuse the first).
- **2b.** `annuity_pv` and `loan_payment`, built from 2a, no repeated formulas.
- **2c.** In `tests/test_annuities.py`, replace the four `pytest.skip(...)` lines with real
  tests. For the Excel one, actually open Excel, and paste the formula into a comment.
- Done when that file shows no skips and no failures.

### Exercise 3: the `Loan` class (~70 min)
- **3a.** `payment` (use `loan_payment`) and `balance(t)` (prospective: PV of what's left).
- **3b.** `schedule()`: a loop carrying the balance forward, appending one dict per year.
- **3c.** `total_interest()`.
- **3d.** Write every test in `tests/test_loans.py` (the expected values are in its docstring).
- Then run `python loan_report.py` and `python loan_report.py 1500000 0.1175 20`
  and compare the second with an Excel amortisation table you build yourself.

### Exercise 4: git + GitHub (~30 min)
▶ **Watch:** [Fireship: Git Explained in 100 Seconds](https://www.youtube.com/watch?v=hwP7WQkmECE), then [Push Your First Project to GitHub](https://www.youtube.com/watch?v=AgCFG1DCe3A)

From the `day2_finmaths` folder:
```powershell
git init
git status                      # .venv should NOT be listed (that's .gitignore working)
git add .
git commit -m "finmaths: interest, annuities, loan schedule with tests"
```
On github.com: **New repository** → name `finmaths` → leave it empty (no README) → Create.
GitHub then shows the commands; they look like:
```powershell
git branch -M main
git remote add origin https://github.com/<your-username>/finmaths.git
git push -u origin main
```
After that, the loop for every change is: edit → `python -m pytest` → `git add .` →
`git commit -m "what changed"` → `git push`. Make at least one more small commit (e.g. a
docstring fix) and push it, so you've done the loop twice.

**Stretch (only if time):** add `def irr(cash_flows, guess=0.1)` to `interest.py` using
bisection (as in Day 1's bond yield), with tests against Excel's `=IRR(...)`.

---

When you're done with the exercises, do the **mini project in MINI_PROJECT.md**, then send me
both together: your `finmaths/` files, your test files, the
`pytest -v` output, and the GitHub link. I'll review, then share model solutions.
