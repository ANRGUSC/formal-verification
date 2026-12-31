def samples(rng):
    t = 3221225472
    edge = [(n, p) for n in [0, 1, 2, 3, 4, 5, 6, 255, 256, 257, 65535, 65536, t - 5, t - 4, t - 3, t - 2, t - 1, t, t + 1, t + 2, 2**32 - 3, 2**32 - 2, 2**32 - 1] for p in (0, 1)]
    for k in range(200):
        yield (list(edge[k]) if k < len(edge) else [rng.choice([rng.randrange(1000), rng.randrange(2**20), rng.randrange(2**32)]), rng.choice([0, 0, 1, 1, 255])]), []
