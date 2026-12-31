def samples(rng):
    big = 2**32 - 3
    for k in range(200):
        ln = [0, 1, big, big][k] if k < 4 else rng.choice([rng.randrange(20), rng.randrange(1000), rng.randrange(big + 1)])
        cur = [0, 0, big, big - 1][k] if k < 4 else rng.choice([ln, ln, 0, rng.randrange(ln + 1)])
        err = 0 if k < 4 else rng.choice([0, 0, 0, 20, 31, 67, 255, rng.randrange(256)])
        depth = 0 if k < 4 else rng.choice([0, 0, 1, 35, rng.randrange(36)])
        yield [ln, cur, err, depth, rng.randrange(2), rng.randrange(1 << 32)], [bytes(rng.randrange(256) for _ in range(19))]
