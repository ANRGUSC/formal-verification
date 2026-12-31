def samples(rng):
    b = lambda n: bytes(rng.randrange(256) for _ in range(n))
    for k in range(200):
        n = [1, 256, 5, 8][k] if k < 4 else rng.randrange(1, 40)
        m = [1, 8, 256, 8][k] if k < 4 else rng.choice([8, 8, 8, 1, rng.randrange(1, 40)])
        req, rsp = bytearray(b(m)), bytearray(b(n))
        c = k % 5
        if c == 0: rsp[0] = req[0]
        if c == 1: req[0] = 0
        if c == 2: req[0] = 1 + rng.randrange(247); rsp[0] = 0
        if c == 3: req[0] = 1 + rng.randrange(247); rsp[0] = req[0] ^ (1 << rng.randrange(8))
        debug = rng.choice([0, 1, 1, 0, -1, rng.randrange(-2**31, 2**31)])
        yield [debug, n], [bytes(req), bytes(rsp), b(16)]
