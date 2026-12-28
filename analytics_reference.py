"""Optional statistical and accounting cross-checks. Run with SciPy 1.11+."""
from math import isclose
import random

from analytics import load, SKILLS


def fmt(n):
    return f"{n//100}.{n%100:02d}"


def statistics(rng):
    from scipy.stats import chisquare, binomtest

    tool = load(SKILLS["experiment"])
    for case in range(200):
        n = rng.randint(60, 900)
        k = rng.randint(10, n-10)
        ci = binomtest(k, n).proportion_ci(method="wilson")
        if not all(isclose(a, b, abs_tol=1e-10) for a, b in zip(tool.wilson(k, n), ci)):
            raise ValueError(f"Wilson bounds in case {case}")
        model = dict(treatment_share=.45, planned_n=n, min_lift_pp=3)
        rows = [dict(unit=str(i), arm="treatment" if i < k else "control", converted=str(i%2))
                for i in range(n)]
        r = tool.analyze(model, rows)
        p = chisquare([k, n-k], [.45*n, .55*n]).pvalue
        if not isclose(r["ratio_p"], p, abs_tol=1e-11):
            raise ValueError(f"Allocation in case {case}")
    print("200 Wilson bounds and allocation checks agree with SciPy")


def accounts(rng):
    tool = load(SKILLS["revenue"])
    for case in range(100):
        pairs = [(rng.choice([0, rng.randint(0, 10000)]), rng.choice([0, rng.randint(0, 10000)]))
                 for _ in range(100)]
        rows = [dict(account=str(i), currency="USD", opening=fmt(a), closing=fmt(b),
                     paid_before=str(1 if a else rng.randint(0, 1)))
                for i, (a, b) in enumerate(pairs)]
        total = sum(a for a, b in pairs)
        model = dict(currency="USD", expected_accounts=len(rows), expected_opening=fmt(total),
                     expected_closing=fmt(sum(b for a, b in pairs)))
        r = tool.analyze(model, rows)
        if (r["grr"] != sum(min(a, b) for a, b in pairs)/total
                or r["nrr"] != sum(b for a, b in pairs if a)/total):
            raise ValueError(f"Retention in case {case}")
    print("10,000 account pairs checked by direct cohort summation")


if __name__ == "__main__":
    statistics(random.Random(923))
    accounts(random.Random(312))
