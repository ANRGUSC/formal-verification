def samples(rng):
    fixed = [bytes(8), b"\xff" * 8, bytes(range(1, 9)), b"\x80" + bytes(7), bytes(7) + b"\x01", bytes(64), b"\xff" * 64]
    for k in range(200):
        b = fixed[k] if k < 7 else bytes(rng.choice([0, 255, rng.randrange(256), rng.randrange(256)]) for _ in range(rng.choice([8, 9, rng.randint(8, 64)])))
        yield [len(b)], [b]
