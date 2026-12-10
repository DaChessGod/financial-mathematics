"""Print an amortisation schedule from PowerShell.

Usage (with the venv active, from the project folder):
    python loan_report.py                     # default example loan
    python loan_report.py 250000 0.11 20      # principal, rate, years
"""
import sys

from finmaths import Loan


def main(args: list[str]) -> None:
    if len(args) == 3:
        principal, rate, years = float(args[0]), float(args[1]), int(args[2])
    else:
        principal, rate, years = 100_000, 0.10, 5

    loan = Loan(principal, rate, years)
    print(loan)
    print(f"Annual payment: R{loan.payment:,.2f}\n")
    print(f"{'Year':>4} {'Opening':>14} {'Interest':>12} {'Principal':>12} {'Closing':>14}")
    for row in loan.schedule():
        print(f"{row['year']:>4} {row['opening']:>14,.2f} {row['interest']:>12,.2f} "
              f"{row['principal']:>12,.2f} {row['closing']:>14,.2f}")
    print(f"\nTotal interest: R{loan.total_interest():,.2f}")


# This block runs only when you run the file directly (python loan_report.py),
# NOT when another file imports it. You'll see it at the bottom of most scripts.
if __name__ == "__main__":
    main(sys.argv[1:])
