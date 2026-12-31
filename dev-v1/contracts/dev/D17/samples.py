JOINED = [(6, 6), (6, 7), (6, 9), (6, 10), (9, 7), (9, 8), (7, 7), (7, 8), (10, 8), (8, 8), (20, 19), (11, 11),
          (2, 3), (3, 2), (0, 5), (5, 0), (13, 4), (4, 5), (13, 13), (1, 14), (1, 12), (0, 0), (20, 20), (19, 20)]

def samples(rng):
    rest = [(a, b) for a in range(21) for b in range(21) if (a, b) not in JOINED]
    rng.shuffle(rest)
    for a, b in (JOINED + rest)[:200]:
        yield [a, b], []
