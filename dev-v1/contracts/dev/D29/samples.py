import struct
def samples(rng):
    edge = [0, 1, 3, 255, 256, 2**31 - 1, -1, -2, -2**31]
    for k in range(200):
        s = edge[k] if k < len(edge) else rng.choice([rng.randrange(1024), rng.randrange(2**31), rng.randrange(1024), -1, -rng.randrange(1, 2**31)])
        rc = lambda: rng.choice([0, 0, -1, rng.randrange(-2**31, 2**31)])
        yield [rc(), rc()], [struct.pack('<iiiii', rng.randrange(248), s, rng.randrange(2), rng.randrange(8), rng.randrange(2**31)),
                             bytes(rng.randrange(256) for _ in range(12))]
