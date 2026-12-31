def samples(rng):
    lens = [0, 1, 2, 75, 76, 77, 78, 79, 80, 81, 82, 126, 127]
    for k in range(200):
        n = lens[k] if k < len(lens) else rng.choice([rng.randrange(20), rng.randrange(128), rng.randrange(70, 128)])
        e, s = (1, 1) if k < 30 else (rng.randrange(256) if rng.random() < .9 else 0, rng.randrange(256) if rng.random() < .85 else 0)
        name = bytes(rng.randrange(1, 256) for _ in range(n)) if k % 3 else bytes(rng.choice(b'abc/._-<>') for _ in range(n))
        yield [e, s], [name + b'\0', bytes(rng.randrange(256) for _ in range(252))]
