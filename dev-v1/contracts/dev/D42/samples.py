def samples(rng):
    for k in range(200):
        n = [0, 1, 2, 31, 32][k] if k < 5 else rng.randrange(33)
        size = rng.randint(max(1, 2 * n), 64) if k % 2 else max(1, 2 * n)
        src = bytes(rng.choice([0, 255, rng.randrange(256), rng.randrange(256)]) for _ in range(2 * n))
        yield [n], [src, rng.randbytes(size)]
