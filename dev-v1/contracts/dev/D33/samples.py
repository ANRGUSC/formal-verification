def samples(rng):
    for k in range(200):
        n = [0, 1, 16, 16][k] if k < 4 else rng.randrange(1, 17)
        ids = list(range(n)); rng.shuffle(ids)
        orphans = [ids.pop() for _ in range(rng.randrange(3)) if len(ids) > 1] if k % 4 == 3 else []
        kinds = rng.sample(range(7), rng.choice([1, 1, 2, 3]))
        roots = [255] * 7; rec = {i: (rng.randrange(65536), 255, 255) for i in orphans}; ports = {}
        def build(ps, mode):
            if not ps: return 255
            m = len(ps) // 2 if mode == 0 else 0 if mode == 1 else len(ps) - 1 if mode == 2 else rng.randrange(len(ps))
            i = ids.pop(); ports[ps[m]] = i
            rec[i] = (ps[m], build(ps[:m], mode), build(ps[m + 1:], mode))
            return i
        have = {}
        for j, kd in enumerate(kinds):
            c = len(ids) if j == len(kinds) - 1 else rng.randrange(len(ids) + 1)
            top = 65536 if kd in (0, 4) else 8192 if kd == 1 else 512
            ps = set(rng.sample([0, 1, 255, 256, top - 1], min(c, 2)))
            while len(ps) < c: ps.add(rng.randrange(rng.choice([32, top])))
            have[kd] = sorted(ps); roots[kd] = build(have[kd], rng.choice([0, 0, 0, 1, 2, 3]))
        kd = rng.choice(kinds) if rng.random() < .85 else rng.randrange(7)
        p = rng.choice(have[kd]) if have.get(kd) and rng.random() < .75 else rng.choice([rng.randrange(65536), rng.randrange(32)] + sum(have.values(), []))
        node = rng.randrange(1, 128); dst = rng.choice([255, 255, node, node, node, rng.randrange(128)])
        if k == 5: node = dst = 0
        nodes = b''.join(bytes([rec[i][0] & 255, rec[i][0] >> 8, rec[i][1], rec[i][2]]) for i in range(n))
        yield [node, dst, kd, p, n], [bytes(roots), nodes]
