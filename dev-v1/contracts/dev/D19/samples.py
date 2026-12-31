def samples(rng):
    sizes = [(0, 0), (0, 5), (5, 0), (5, 5), (8, 3), (3, 8), (64, 64), (64, 1), (1, 64), (64, 0)]
    for k in range(200):
        old, new = sizes[k // 8] if k < 80 else (rng.randrange(65), rng.choice([0, 1, rng.randrange(65), rng.randrange(65)]))
        flags = [k & 1, k >> 1 & 1, k >> 2 & 1] if k < 80 else [rng.choice([0, 1, 255]), rng.choice([0, 1, 1, 1]), rng.choice([0, 0, 0, 1, 128])]
        yield flags + [old, new], [bytes(rng.randrange(256) for _ in range(old)), bytes(rng.randrange(256) for _ in range(70))]
