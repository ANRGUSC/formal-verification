def samples(rng):
    e = [0, 1, 2, 65535, 65536, 65537, 2**31 - 1, 2**31, 2**32 - 1]
    edge = [(a, b) for a in e for b in e]
    for k in range(200):
        a, b = edge[k] if k < len(edge) else (rng.randrange(2**32), rng.choice([rng.randrange(1, 100), rng.randrange(2**16), rng.randrange(2**32)]))
        yield [a, b], []
