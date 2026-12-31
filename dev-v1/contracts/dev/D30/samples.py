def samples(rng):
    edge = [(c, b) for c in (0, 1, 0x7FFF, 0x8000, 0xFFFF) for b in (0, 1, 0x7F, 0x80, 0xFF)]
    for k in range(200):
        c, b = edge[k] if k < len(edge) else (rng.randrange(65536), rng.randrange(256))
        yield [c, b], []
