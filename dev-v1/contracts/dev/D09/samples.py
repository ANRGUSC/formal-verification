def samples(rng):
    for k in range(200):
        d, n = [(0, 0), (0xffffffff, 0xffffffff), (4096, 32768)][k] if k < 3 else rng.choice([(0, 0), (rng.randrange(1 << 32), 1 << rng.randrange(8, 16)), (rng.randrange(1 << 32), rng.randrange(1 << 32))])
        s = bytes([[0, 255][k]] * 60) if k < 2 else bytes(rng.randrange(256) for _ in range(60))
        yield [d, n], [s + bytes([rng.randrange(2), rng.choice([0, 1, 2, rng.randrange(256)])])]
