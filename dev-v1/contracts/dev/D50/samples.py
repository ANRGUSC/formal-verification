def samples(rng):
    edge = [0, 1, 4, 100, 200, 300, 400, 1900, 1970, 2000, 2023, 2024, 2100, -1, -4, -100, -400, -401,
            2**31 - 1, 2**31 - 4, -2**31, -2**31 + 48]
    for k in range(200):
        if k < len(edge):
            y = edge[k]
        else:
            step = [1, 4, 100, 400][k % 4]
            limit = 2**31 - 1 if k % 3 == 0 else 200000
            y = step * rng.randint(-limit // step + 1, limit // step)
        yield [y], []
