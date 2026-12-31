import struct
def samples(rng):
    for k in range(200):
        if k < 12: m, n = [(0, 0), (1, 0), (1, 1), (8, 16), (8, 8), (8, 9), (1, 16), (2, 1), (8, 0), (3, 3), (8, 1), (4, 4)][k]
        else: m, n = rng.randrange(1, 9), rng.choice([rng.randrange(17), rng.randrange(6)])
        kinds = [rng.choice([0, 1, 1, 0, 2, 3, 4, 5, 6, 7]) for _ in range(m)]
        if k == 10: kinds = [1, 0] * 4
        kids = []
        for i in range(m):
            c = [255, 255]
            if kinds[i] < 2:
                for j in range(2):
                    if i + 1 < m and rng.random() < .6: c[j] = rng.randrange(i + 1, m)
                if k == 10 and i + 1 < m: c = [i + 1, 255]
            kids.append(c)
        items = [rng.randrange(m) for _ in range(n)] if k != 10 else [0]
        owners = items + [x for c in kids for x in c if x != 255]
        values = b''
        for i in range(m):
            r = owners.count(i) + (0 if k == 10 else rng.choice([0, 0, 0, 1, 2, rng.randrange(2**31 - 64), 2**32 - 2 - 64 - rng.randrange(2**30)]))
            values += bytes([kinds[i], *kids[i], rng.randrange(256)]) + struct.pack('<I', 0xFFFFFFFF if kinds[i] > 4 else max(r, 1))
        yield [m, n], [values, bytes(items)]
