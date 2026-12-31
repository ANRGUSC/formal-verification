def samples(rng):
    for k in range(200):
        if k < 64:  # every alphabet entry in every position
            v = sum(((k + 17 * j) % 64) << (6 * j) for j in range(4))
        else:
            v = [0, 2**24 - 1][k - 64] if k < 66 else rng.randrange(2**24)
        n = [4, 5, 64][k % 5] if k % 5 < 3 else rng.randint(4, 64)
        yield [n], [v.to_bytes(3, "little"), rng.randbytes(n)]
