def samples(rng):
    for k in range(200):
        h = bytearray(rng.randrange(256) for _ in range(17))
        if k < 12: h[:] = bytes(17)
        elif k < 24: h[:] = b'\xff' * 17
        h[15] = 4 + k % 12
        if k % 2: h[16] = rng.randrange(3, h[15])
        yield [], [bytes(h)]
