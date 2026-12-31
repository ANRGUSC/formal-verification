def samples(rng):
    edge = [-1, -2, -3, -4, -5, 0, 1, -6, 5, 2**31 - 1, -2**31, 255, 251, 65535]
    for k in range(200):
        e = edge[k] if k < len(edge) else -rng.randrange(1, 6) if k % 4 else rng.randrange(-2**31, 2**31)
        yield [e], [bytes(rng.randrange(256) for _ in range(64))]
