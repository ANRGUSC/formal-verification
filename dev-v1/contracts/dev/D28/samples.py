import struct
S = 1000000
def samples(rng):
    for k in range(200):
        big = k % 10 == 9
        now = rng.choice([0, 1, 2**63 - 1, 30 * S, 30 * S + 1]) if big else rng.randrange(20 * S, 200 * S)
        near = lambda c: min(max(c + rng.choice([-1, 0, 0, 1, rng.randrange(-5 * S, 5 * S)]), 0), 2**63 - 1)
        nsub = min(k, 4) if k < 6 else rng.randrange(5)
        subs = []
        while len(subs) < nsub:
            kind = rng.randrange(7)
            top = [0xFFFF, 8191, 511, 511, 0xFFFF, 255, 255][kind]
            port = rng.choice([rng.randrange(top + 1), rng.randrange(8), top, {1: 7509, 4: 341}.get(kind, 5)])
            if (kind, port) not in [s[:2] for s in subs]:
                subs.append((kind, port, rng.choice([0, 2 * S, 2 * S, 40 * S, 30 * S, rng.randrange(60 * S), 2**63 - 1 if big else 0])))
        ses = []
        for _ in range(rng.choice([0, 1, 1, 2, 2]) if nsub else 0):
            o, node = rng.randrange(nsub), rng.randrange(128)
            if (o, node) in [s[:2] for s in ses]: continue
            t = subs[o][2]
            last = rng.choice([near(now), near(now - t), near(now - t), near(now - 30 * S), near(now - 60 * S), -2**63])
            ages = []
            for _ in range(8):
                a = 2**32 - 1
                if last >= 0 and rng.random() < .35:
                    a = last - near(now - max(30 * S, t)) if rng.random() < .7 else rng.randrange(90 * S)
                    a = min(max(a, 0), last, 2**32 - 2)
                ages.append(a)
            ses.append((o, node, last, ages))
        ids = [rng.randrange(1 << 22) for _ in range(3)]
        tx = b''
        ntx = min(k, 4) if k < 6 else rng.choice([0, 1, 2, 3, 3, 4, 4, 4])
        for _ in range(ntx):
            fd = rng.randrange(2)
            left = rng.choice([(1, 1), (2, 2), (3, 3), (0, 2), (3, 1), (1, 0), (rng.randrange(4), rng.randrange(1, 4))])
            dl = rng.choice([near(now), now + rng.randrange(S) if not big else 2**63 - 1, 2**63 - 1, 2**63 - 1, now, max(now - 1, 0), -1])
            tx += struct.pack('<Iq', rng.choice(ids), dl) + bytes([fd | rng.choice([0, 0, 2]), *left])
            for _ in range(3): tx += bytes([rng.randrange(1, 16 if fd else 9), rng.randrange(256) if rng.random() < .5 else 2 * rng.randrange(128), rng.choice([0, 0, 0, 1, rng.randrange(101)])])
        flags = 15 if k < 40 else rng.choice([15, 14, 13, 11, 8, 9, rng.randrange(16)])
        acc = lambda: rng.choice([255, 255, 0, 1, rng.randrange(8), rng.randrange(8)])
        yield [now, rng.choice([3, 3, 3, 1, 2, 0, rng.randrange(256)]), rng.randrange(128), rng.choice([0, 1, 2, 3, 4, 6, 8]), flags, acc(), acc(), nsub, len(ses), ntx], [
            b''.join(struct.pack('<BHq', *s) for s in subs), b''.join(struct.pack('<BBq8I', o, n, l, *a) for o, n, l, a in ses), tx,
            bytes(rng.randrange(256) for _ in range(534))]
