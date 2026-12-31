def samples(rng):
    for k in range(200):
        f = [k >> 2 & 1, k >> 1 & 1, k & 1] if k < 8 else [rng.choice([0, 1, 1, rng.randrange(256)]) for _ in range(3)]
        yield f, [bytes(rng.randrange(256) for _ in range(5))]
