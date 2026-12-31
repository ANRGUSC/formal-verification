def samples(rng):
    u32 = lambda: rng.choice([1, 0x80000000, 0xffffffff, rng.randrange(1, 1 << 32), rng.randrange(1, 1 << 32)])
    for k in range(200):
        seed, cur, init = 0, 0, 0
        mode = k % 8
        if mode in (0, 1): seed = u32()
        elif mode == 2: seed, cur, init = rng.choice([0, u32()]), u32(), rng.randrange(2)
        elif mode == 3: seed, init = rng.choice([0, u32()]), 1
        fd = rng.choice([-1, 0, 3, 3, rng.randrange(1 << 31)])
        nread = rng.choice([-1, 0, 1, 2, 3, 4, 4, 4, 4, 4])
        sec, usec, pid = rng.choice([0, rng.randrange(1 << 33), rng.randrange(1 << 63)]), rng.randrange(1000000), rng.randrange(1, 1 << 31)
        data = bytes(rng.randrange(256) for _ in range(4))
        if k == 4: fd, nread, data = 3, 4, bytes(4)
        if k in (5, 6):
            fd, nread, sec, usec = (-1, 4, pid ^ usec, usec) if k == 5 else (0, 3, (7 << 32) | (pid ^ usec), usec)
        if k == 7: fd, nread, data = 0, 4, b"\0\0\0\1"
        yield [seed, cur, init, rng.choice([1, 2, 255, rng.randrange(1, 256)]), u32(), fd, nread, sec, usec, pid], [data, bytes(rng.randrange(256) for _ in range(8))]
