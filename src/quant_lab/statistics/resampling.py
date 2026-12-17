"""Q001 inference. Returns are integer tenths of a pip until final division."""
from collections import defaultdict
from itertools import combinations

import numpy as np


def circular_months(months, size, draws, seed):
    """Resample consecutive circular calendar months, truncating the final block."""
    if min(months, size, draws) < 1:
        raise ValueError("Invalid sample dimensions")
    starts = np.random.Generator(np.random.PCG64(seed)).integers(
        months, size=(draws, (months + size - 1) // size))
    return ((starts[:, :, None] + np.arange(size)) % months).reshape(draws, -1)[:, :months]


def holm(p):
    """Step-down adjusted p-values. Never silently reduce the family."""
    if not p or any(v is None or not 0 <= v <= 1 for v in p.values()):
        raise ValueError("Unestimable family")
    result, floor = {}, 0.0
    for i, key in enumerate(sorted(p, key=p.get)):
        floor = max(floor, min(1., (len(p) - i) * p[key]))
        result[key] = floor
    return result


def tail(hits, draws):
    return (1 + int(hits)) / (1 + draws)


def bootstrap(rows, first_year, index):
    """Rows are (fixing date, is_gotobi, pip_tenths). Each trade has equal weight."""
    repeats, months = index.shape
    # Columns = sum G, count G, sum C, count C. Preserve empty calendar months.
    by_month = np.zeros((months, 4), dtype=np.int64)
    for day, event, value in rows:
        i = 12 * (day.year - first_year) + day.month - 1
        if not 0 <= i < months:
            raise ValueError("Date outside sample")
        j = 0 if event else 2
        by_month[i, j] += value
        by_month[i, j+1] += 1
    g, n, c, m = map(int, by_month.sum(axis=0))
    bg, bn, bc, bm = by_month[index].sum(axis=1).T
    if not n or not m or np.any(bn == 0) or np.any(bm == 0):
        raise ValueError("Unestimable group, no inference")
    stats = dict(n_g=n, n_c=m, control=c/(10*m))
    distributions = {}
    for name, num, den, bnum, bden in (
        ("delta", g*m - c*n, n*m, bg*bm - bc*bn, bn*bm),
        ("gotobi", g, n, bg, bn)
    ):
        # Centered one-sided null: T* - T >= T. Keep equality exact for these data.
        hits = int(np.count_nonzero(bnum * den >= 2 * num * bden))
        values = bnum / (10 * bden)
        lo, hi = np.quantile(values, [.025, .975], method="linear")
        stats.update({name: num/(10*den), name+"_lo": float(lo), name+"_hi": float(hi),
                      name+"_hits": hits, name+"_p": tail(hits, repeats)})
        distributions[name] = values
    return stats, distributions


def permutation(rows, draws, seed):
    """Uniformly choose k of n valid dates in each year-month-weekday stratum."""
    rng = np.random.Generator(np.random.PCG64(seed))
    groups = defaultdict(list)
    for d, event, value in sorted(rows):
        groups[(d.strftime("%Y-%m"), d.isoweekday())].append((event, value))
    n = sum(int(e) for d, e, v in rows)
    m = len(rows) - n
    if not n or not m:
        raise ValueError("Unestimable group")
    observed = sum(v for d, e, v in rows if e)
    total = sum(v for d, e, v in rows)
    simulated = np.zeros(draws, dtype=np.int64)
    strata = []
    for (month, weekday), group in sorted(groups.items()):
        k = sum(int(e) for e, v in group)
        choices = np.array([sum(x) for x in combinations([v for e, v in group], k)], dtype=np.int64)
        # Equal values still represent different choices of dates.
        strata.append(dict(month=month, iso_weekday=weekday, n_g=k, n_c=len(group)-k,
                           choices=len(choices), fixed=int(len(choices)==1)))
        if len(choices) == 1:
            simulated += choices[0]
        else:
            simulated += choices[rng.integers(len(choices), size=draws)]
    # Counts and total are fixed. Delta is strictly increasing in the Gotobi sum.
    hits = int(np.count_nonzero(simulated >= observed))
    placebo = simulated / (10*n) - (total - simulated) / (10*m)
    return dict(placebo_p=tail(hits, draws), placebo_hits=hits, strata=len(strata),
                fixed=sum(s["fixed"] for s in strata)), strata, placebo
