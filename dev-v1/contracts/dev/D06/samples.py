def samples(rng):
    edge = [(0, 0, 0), (1, 0, 1), (8, 0, 8), (64, 56, 8), (64, 56, 0xffffffff), (64, 64, 0), (9, 1, 9), (64, 63, 1), (3, 0x7fffffff, 0), (3, -1, 0)]
    for k in range(200):
        if k < len(edge): n, idx, nb = edge[k]
        else:
            n = rng.randrange(1, 65)
            nb = rng.choice([rng.randrange(9), 8, rng.randrange(9, 100), rng.randrange(1 << 32)])
            nb = min(nb, n) if n < 8 else nb
            idx = rng.randrange(n - min(nb, 8) + 1)
        yield [n, idx, nb], [bytes(1 if k == 2 else rng.randrange(2) for _ in range(n))]
