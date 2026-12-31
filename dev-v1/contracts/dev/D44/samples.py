def samples(rng):
    edge = [0, 1, -1, 127, -128, 128, -129, 2**63 - 1, -2**63]
    cases = [(v, n) for v in edge for n in range(1, 9)]
    for k in range(200):
        if k < len(cases):
            v, n = cases[k]
        else:
            n = rng.randint(1, 8)
            w = 8 * n if k % 2 else 64  # half of them fit in n bytes
            v = rng.randrange(-2**(w - 1), 2**(w - 1))
        yield [v, n], []
