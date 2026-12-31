def samples(rng):
    for k in range(200):
        self = 1 if k % 5 else [8, 0, 2, 3, 4, 5, 6, 7][k // 5 % 8]
        n = [0, 1, 16, 16, 16, 8][k] if k < 6 else rng.randrange(17)
        e = b""
        for j in range(n):
            t = (0 if k == 2 else 1 if k == 3 else j % 8) if k < 5 else rng.randrange(8)
            real = [i for i in range(j) if e[2 * i] < 8]
            if k > 5 and real and rng.random() < .2:
                o = rng.choice(real)
                e += bytes([8 + o, 0])
                uses = 1 + sum(e[2 * i] == 8 + o for i in range(j + 1))
                if e[2 * o] < 5 and (e[2 * o + 1] < uses or rng.random() < .5): e = e[:2 * o + 1] + bytes([uses]) + e[2 * o + 2:]
                continue
            e += bytes([t, 255 if t > 4 else 1 if k < 5 else rng.choice([1, 1, 2, 3, 254, rng.randrange(1, 255)])])
        yield [self, rng.choice([1, 2, 0xffffffff, rng.randrange(1, 1 << 32)]), rng.randrange(n, 17), n], [e, bytes(rng.randrange(256) for _ in range(16 + n))]
