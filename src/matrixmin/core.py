"""The counting and the search. Every possible set of browsers is scored, so the answer is exact.

A result table maps a test to one letter per browser:
  p  passed        -  no verdict (missing, skipped, or not comparable)
  a, b, c ...  failed; the same letter means the same failure result
"""

from collections import Counter
from itertools import combinations

LIMIT = 18  # 2**18 sets take about a second


def problems(rows, columns=None, apart=False):
    """Count the problems by which browsers show them.

    A problem is a test that fails in at least one browser and passes in at least one other.
    A test that fails everywhere is left out: any browser finds it, so it can't help to choose.
    With `apart`, different failures of one test count as different problems, and then a test
    that fails everywhere in different ways counts too.
    Returns (counts by bit mask, tests compared, tests that fail everywhere).
    """
    out, compared, everywhere = Counter(), 0, 0
    for row in rows:
        if columns is not None:
            row = "".join(row[i] for i in columns)
        if "-" in row:
            continue
        compared += 1
        kinds = set(row) - {"p"}
        if not kinds:
            continue
        if "p" not in row:
            everywhere += 1
            if not apart or len(kinds) == 1:
                continue
        for group in kinds if apart else [kinds]:
            out[sum(1 << i for i, x in enumerate(row) if x in group)] += 1
    return out, compared, everywhere


class Search:
    """Knows, for every set of browsers, how many problems it catches."""

    def __init__(self, names, counts):
        if len(names) > LIMIT:
            raise ValueError(f"{len(names)} browsers is too many to try every set; the limit is {LIMIT}")
        self.names, self.counts, n = list(names), counts, len(names)
        self.total = sum(counts.values())
        inside = [0] * (1 << n)  # inside[m]: problems seen only by browsers in m
        for mask, c in counts.items():
            inside[mask] += c
        for i in range(n):
            bit = 1 << i
            for m in range(1 << n):
                if m & bit:
                    inside[m] += inside[m ^ bit]
        self._inside, self._all = inside, (1 << n) - 1

    def mask(self, chosen):
        for c in chosen:
            if c not in self.names:
                raise ValueError(f"no results for {c}; there are results for {', '.join(self.names)}")
        return sum(1 << self.names.index(c) for c in set(chosen))

    def caught(self, chosen):
        return self.total - self._inside[self._all ^ self.mask(chosen)]

    def share(self, chosen):
        return self.caught(chosen) / self.total if self.total else 1.0

    def sets(self, size, must=()):
        """Every set of this size, best first. Ties go in the order the browsers were given."""
        found = [c for c in combinations(self.names, size) if set(must) <= set(c)]
        return sorted(found, key=lambda c: -self.caught(c))

    def best(self, size, must=()):
        return self.sets(size, must)[0]

    def smallest(self, target, cost=None, must=()):
        """The cheapest set that reaches the target share. Without costs, that is the smallest."""
        self.mask(must)
        cost = cost or {}
        self.mask(cost)
        need, best = target * self.total - 1e-9, None
        for size in range(max(1, len(set(must))), len(self.names) + 1):
            for c in combinations(self.names, size):
                got = self.caught(c)
                if got < need or not set(must) <= set(c):
                    continue
                key = (sum(cost.get(x, 1) for x in c), size, -got)
                if best is None or key < best[0]:
                    best = (key, c)
        return best[1]

    def order(self, chosen):
        """The chosen browsers, most useful first, each with what it adds to those before it."""
        left, done, out = list(chosen), [], []
        while left:
            nxt = max(left, key=lambda x: self.caught(done + [x]))
            before = self.caught(done) if done else 0
            done.append(nxt)
            left.remove(nxt)
            out.append((nxt, self.caught(done) - before))
        return out

    def only(self, name):
        """Problems that no other browser shows."""
        return self.counts.get(self.mask([name]), 0)

    def shows(self, name):
        bit = self.mask([name])
        return sum(c for m, c in self.counts.items() if m & bit)

    def most_failures(self, size):
        """The simple rival: take the browsers that show the most problems, ignoring overlap."""
        return tuple(sorted(self.names, key=lambda n: -self.shows(n))[:size])

    def one_at_a_time(self, size):
        """The stronger simple rival: keep adding whichever browser helps most right now."""
        done = []
        while len(done) < size:
            done.append(max((n for n in self.names if n not in done), key=lambda n: self.caught(done + [n])))
        return tuple(done)
