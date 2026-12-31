def samples(rng):
    edge = [(t, n) for t in (0, 1, 2, 3, 4) for n in (0, 1, 31, 32, 64) if t or n < 32]
    for k in range(200):
        t, n = edge[k] if k < len(edge) else (rng.randrange(5), rng.randrange(32) if rng.random() < .5 else rng.randrange(65))
        if t == 0: n = min(n, 31)
        a = n if rng.random() < .4 else rng.randrange(n, 65)
        d = bytes(rng.choice([0, 32 + rng.randrange(95), 97 + rng.randrange(26), rng.randrange(256)]) for _ in range(n))
        yield [t, n, a, rng.choice([1, 255]) if k >= len(edge) and k % 9 == 0 else 0], [d, bytes(rng.randrange(256) for _ in range(74))]
