def samples(rng):
    lo, hi = -2**31, 2**31 - 1
    vals = [lo, lo + 1, -146098, -146097, -146096, -401, -400, -399, -1, 0, 1, 399, 400, 146097, hi]
    edge = [(v, d) for d in (1, 400, 146097, hi) for v in vals]
    for k in range(200):
        if k < len(edge): v, d = edge[k]
        else:
            d = rng.choice([400, 146097, 2, rng.randrange(1, 1000), rng.randrange(1, 2**31)])
            v = rng.choice([rng.randrange(-300000, 300000), rng.randrange(lo, hi + 1), max(lo, min(hi, d * rng.randrange(-9, 9)))])
        yield [v, d], []
