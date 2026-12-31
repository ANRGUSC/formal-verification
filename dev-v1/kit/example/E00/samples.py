def samples(rng):
    for k in range(200):
        n = 0 if k == 0 else rng.randrange(17)
        yield [n], [bytes(rng.choice([0, rng.randrange(256)]) for _ in range(n)), bytes([rng.randrange(256)])]
