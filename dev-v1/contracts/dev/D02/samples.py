LEN = [0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64]
def samples(rng):
    for k in range(200):
        dlc = k % 16
        null = 1 if k % 10 == 9 else 0
        rc = rng.choice([1, 1, 1, 2, 3, (1 << 28) - 1, rng.randrange(1, 1 << 28)])
        q = rng.choice([1, 2, 0xffffffff, rng.randrange(1, 100), rng.randrange(1, 1 << 32)])
        if null: q = rng.choice([0, q])
        yield [null, dlc, rc, q, rng.choice([0, 0xffffffff, rng.randrange(1000)])], [bytes(rng.randrange(256) for _ in range(LEN[dlc])), bytes(rng.randrange(256) for _ in range(21))]
