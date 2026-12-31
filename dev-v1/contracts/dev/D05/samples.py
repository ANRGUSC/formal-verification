def samples(rng):
    v = lambda: rng.choice([0, 1, 0x7fffffff, 0x80000000, 0xffffffff, rng.randrange(256), rng.randrange(1 << 32), rng.randrange(1 << 32), rng.randrange(1 << 32)])
    for k in range(200):
        a = [v() for _ in range(5)]
        if k == 0: a = [0] * 5
        if k == 1: a = [0xffffffff] * 5
        if k % 5 == 2: a[1] = 0
        if k % 5 == 3: a[2] = 0
        if k % 5 == 4: a[3] = a[4] = 0
        yield a, [bytes(rng.randrange(256) for _ in range(24))]
