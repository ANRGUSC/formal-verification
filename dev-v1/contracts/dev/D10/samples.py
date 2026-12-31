def samples(rng):
    T = [2, 4, 5, 12, 0x84, 0x85]
    for k in range(200):
        types = [4] + [rng.choice(T) if rng.random() < .9 else rng.randrange(256) for _ in range(35)]
        depth = [0, 1, 35][k % 3] if k < 9 else rng.choice([0, 1, 2, 35, rng.randrange(36), rng.randrange(36)])
        err = 0 if rng.random() < .8 else rng.choice([1, 5, 7, 255, rng.randrange(1, 256)])
        major = types[depth] if rng.random() < .5 else rng.choice(T + [rng.randrange(256)])
        yield [major], [bytes([err, depth]), bytes(types)]
