# Negative modes (2^31 or more) with a context are left out: the manual promises EINVAL, the code returns 0. See notes.
def samples(rng):
    edge = [(c, m) for c in (0, 1) for m in (0, 2, 4, 6, 1, 8, 255, 256, 2**31 - 1)] + [(0, 2**31), (0, 2**32 - 1)]
    for k in range(200):
        c, m = edge[k] if k < len(edge) else (rng.choice([0, 1, 1, 1, 255]), rng.choice([0, 2, 4, 6, 2, 4, 6, rng.randrange(256), rng.randrange(2**31)]))
        w = [rng.choice([0, 22, 11]), rng.randrange(248), rng.choice([-1, 3, 7]), rng.randrange(2), rng.choice([0, 2, 4, 6]), rng.randrange(8)]
        if k % 3 == 0: w = [rng.randrange(-2**31, 2**31) for _ in w]
        yield [c, m], [b''.join((x & 0xffffffff).to_bytes(4, 'little') for x in w)]
