def samples(rng):
    edge = [(l, n) for l in (2, 3, 64) for n in (0, 1, 255, 256, 0x1234, 0x8000, 0xFFFF)]
    for k in range(200):
        l, n = edge[k] if k < len(edge) else (rng.choice([2, 4, 8, rng.randrange(2, 65)]), rng.randrange(65536))
        yield [l, n], [bytes(rng.randrange(256) for _ in range(l))]
