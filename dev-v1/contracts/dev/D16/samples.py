def samples(rng):
    rb = lambda n: bytes(rng.choice([0, 32, rng.randrange(256)]) for _ in range(n))
    fixed = [([], 0), ([], 3), ([0], 5), ([0, 0], 0), ([5], 2), ([128], 16), ([16] * 8, 16), ([1, 0, 0, 1], 1), ([31, 32, 33], 1), ([0] * 8, 16), ([64, 64], 16), ([0, 128], 0)]
    for k in range(200):
        if k < len(fixed): lens, sl = fixed[k]
        else:
            lens, left = [], 128
            for _ in range(rng.randrange(1, 9)):
                n = min(left, rng.choice([0, 1, rng.randrange(8), rng.randrange(40)])); lens.append(n); left -= n
            sl = rng.choice([0, 1, 1, 2, rng.randrange(17)])
        yield [len(lens), sl], [bytes(lens), rb(sum(lens)), rb(sl), bytes(rng.randrange(256) for _ in range(256))]
