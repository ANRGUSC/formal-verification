def samples(rng):
    edge = [0, 1, -1, 8, 260, 261, 2**31 - 1, -2**31]
    for k in range(200):
        n = len_ = rng.randrange(8, 32)
        if k < len(edge): n, len_ = edge[k], min(max(edge[k], 0), 260) if edge[k] < 262 else 260
        elif k % 10 == 0: n = rng.randrange(-2**31, 2**31)
        c = b''.join(x.to_bytes(4, 'little') for x in
                     (rng.choice([255, 1, 17, rng.randrange(2**32)]), rng.randrange(1024), rng.randrange(2), rng.choice([0, 2, 4, 6]), rng.randrange(256)))
        yield [n], [bytes(rng.randrange(256) for _ in range(len_)), c]
