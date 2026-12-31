# Left out on purpose: nb below 1 with a context and a destination, where the original sets another errno than documented.
def samples(rng):
    rb = lambda n: bytes(rng.randrange(256) for _ in range(n))
    def frame(tid, nb, f=4, cnt=None, proto=0, body=None):
        cnt = 2 * nb if cnt is None else cnt
        body = rb(cnt) if body is None else body
        return tid.to_bytes(2, 'big') + proto.to_bytes(2, 'big') + ((3 + len(body)) & 0xffff).to_bytes(2, 'big') + bytes([rng.randrange(256), f, cnt & 255]) + body
    def case(k):
        nc = nd = 0; addr = rng.choice([0, 1, 107, 65535, rng.randrange(65536)]); nb = rng.choice([1, 2, 3, 5, 8, 13])
        slave = rng.choice([0, 1, 17, 247, 255]); tid = rng.choice([0, 1, 254, 255, 65534, 65535, rng.randrange(65536)])
        sent = 12; err = 0; closed = rng.randrange(3); debug = rng.choice([0, 0, 1, 255]); chunk = rng.choice([1, 2, 3, 7, 300, 2**32 - 1]); t = (tid + 1) & 0xffff
        kind = k % 25
        if k in (1, 2): nb = 125 if k == 1 else 124
        rx = frame(t, nb)
        if kind == 5: rx = frame(t, nb, 0x84, body=b'', cnt=rng.randrange(16))
        elif kind == 6: rx = frame(t, nb, rng.choice([0x83, 0x80, 0xff]), body=b'', cnt=2)
        elif kind == 7: rx = rx[:rng.randrange(len(rx))]
        elif kind == 8: rx = rx[:rng.choice([0, 7, 8, 9])]
        elif kind == 9: rx = rx + rb(rng.randrange(1, 9))
        elif kind == 10: rx = frame((t + rng.choice([1, 256, 65535])) & 0xffff, nb)
        elif kind == 11: rx = frame(t, nb, proto=rng.choice([1, 256]))
        elif kind == 12: rx = frame(t, nb, rng.choice([1, 2, 3, 17, 23, 0]))
        elif kind == 13: rx = frame(t, nb, cnt=2 * nb + rng.choice([-2, -1, 1, 2]))
        elif kind == 14: rx = frame(t, nb, cnt=rng.choice([252, 253, 251, 255]), body=rb(255))
        elif kind == 15: rx = frame(t, nb, rng.choice([5, 6, 15, 16, 22]), body=rb(rng.choice([2, 3, 5, 9])))
        elif kind == 16: rx = frame(t, nb, rng.choice([7, 8, 24, 100]), body=b'')
        elif kind == 17: nb = rng.choice([126, 127, 128, 65537, 2**31 - 1])
        elif kind == 18: nc, nd = rng.choice([(1, 0), (0, 1), (1, 1), (255, 0)]); nb = rng.choice([nb, 0, -1, 126])
        elif kind == 19: sent, err = -1, rng.choice([9, 32, 104, 110, 1])
        elif kind == 20: sent = rng.randrange(1, 12)
        elif kind == 21: rx = rb(rng.randrange(40))
        elif kind == 22: nb = rng.randrange(1, 126); rx = frame(t, nb)
        if closed == 2 and err == 0: err = rng.choice([4, 5, 9, 104, 113])
        return [nc, nd, addr, nb, slave, tid, sent, err, closed, chunk, debug, len(rx)], [rx, rb(250), rb(23)]
    for k in range(200):
        yield case(k)
