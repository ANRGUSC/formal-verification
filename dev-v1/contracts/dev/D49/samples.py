def samples(rng):
    for k in range(200):
        nbytes = k % 8 + 1
        size = nbytes if k % 3 == 0 else rng.randint(nbytes, 64)
        if k < 16:
            b = [bytes(size), b"\xff" * size][k // 8]
        else:
            b = bytes(rng.choice([0, 255, rng.randrange(256), rng.randrange(256)]) for _ in range(size))
        yield [size, nbytes], [b]
