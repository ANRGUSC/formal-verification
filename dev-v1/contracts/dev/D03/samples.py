def samples(rng):
    first = [0, 19, 20, 39, 40, 255, 128, 127] + list(range(21, 39))
    rest = [x for x in range(256) if x not in first]
    rng.shuffle(rest)
    for x in (first + rest)[:200]:
        yield [x], []
