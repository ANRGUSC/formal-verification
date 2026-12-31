def samples(rng):
    for k in range(200):
        nbytes = k % 8 + 1
        top = 256**nbytes
        if k < 40:  # smallest, largest, largest one byte shorter and one more, top bit
            n = [0, top - 1, top // 256 - 1, top // 256, top // 2][k // 8]
        else:
            n = rng.randrange(256 ** rng.randint(1, nbytes) if k % 3 == 0 else top)
        size = nbytes if k % 4 == 0 else rng.randint(nbytes, 64)
        yield [size, n, nbytes], [rng.randbytes(size)]
