def samples(rng):
    for k in range(200):
        w = 4 + k % 3
        ibs = [1, 32, 16][k // 3] if k < 9 else rng.randrange(1, 33)
        need = ibs + (1 << w)
        n = need if k < 9 else rng.randrange(need, 113)
        f = bytes(rng.randrange(256) for _ in range(10)) + bytes([rng.choice([rng.randrange(7), rng.randrange(256)]), rng.randrange(256), rng.randrange(256), w, rng.randrange(3, w), ibs, 0])
        yield [n], [f, bytes(rng.randrange(1, 256) if rng.random() < .9 else 0 for _ in range(n))]
