def samples(rng):
    e64 = [0, 1, 2**63 - 1, 2**63, 2**64 - 2, 2**64 - 1]
    e32 = [0, 0x7F, 0x80, 0x1FFFFFFF, 0x20000000, 0xFFFFFFFF]
    for k in range(200):
        q = lambda e, b: e[k % 6] if k < 12 else rng.choice([rng.randrange(1 << b), rng.randrange(1000)])
        yield [q(e64, 64), q(e32, 32) if k < 12 else rng.randrange(1 << 29), rng.choice([0, 1, 1, rng.randrange(256)]), q(e32, 32),
               q(e64, 64), q(e64, 64), int(k % 12 < 6) if k < 24 else rng.choice([0, 1, 1, rng.randrange(256)]),
               rng.choice([0, 255, 0xA5, rng.randrange(256)])], [bytes(rng.randrange(256) for _ in range(48))]
