import struct

def head(rng, major, arg, wide=0):
    need = 0 if arg < 24 else 1 if arg < 256 else 2 if arg < 65536 else 3 if arg < 2**32 else 4
    w = max(need, wide)
    return bytes([major << 5 | (arg if w == 0 else 23 + w)]) + (arg.to_bytes(1 << w - 1, 'big') if w else b'')

def integer(rng, v=None):
    if v is None:
        v = rng.choice([0, 1, 5, 23, 24, 255, 256, 65535, 2**32, 2**63 - 1, 2**63, 2**64 - 1, -1, -24, -25, -256, -2**32, -2**63, rng.randrange(1000), -rng.randrange(1, 1000)])
    wide = rng.choice([0] * 9 + [1, 2, 3, 4])                       # sometimes longer than needed
    return head(rng, 0, v, wide) if v >= 0 else head(rng, 1, -1 - v, wide)

def raw(rng, n):
    return bytes(rng.randrange(256) for _ in range(n))

def text(rng, s=None):
    s = raw(rng, rng.choice([0, 1, 3, 6, 11])) if s is None else s
    return head(rng, 3, len(s)) + s

def bstr(rng, s=None):
    s = raw(rng, rng.choice([0, 1, 2, 7])) if s is None else s
    return head(rng, 2, len(s)) + s

def tag(rng, t, x):
    return head(rng, 6, t) + x

def seq(rng, major, parts, n, indef):
    return bytes([major << 5 | 31]) + b''.join(parts) + b'\xff' if indef else head(rng, major, n) + b''.join(parts)

def value(rng, depth=0, simple=False):
    k = rng.randrange(8 if simple or depth > 2 else 14)
    if k < 2: return integer(rng)
    if k == 2: return text(rng)
    if k == 3: return bstr(rng)
    if k == 4: return rng.choice([b'\xf4', b'\xf5', b'\xf6', b'\xf7', b'\xe0', b'\xf8\x20', b'\xf8\xff'])
    if k == 5: return rng.choice([b'\xf9' + raw(rng, 2), b'\xfa' + raw(rng, 4), b'\xfb' + raw(rng, 8)])
    if k == 6: return tag(rng, rng.choice([6, 21, 61, 55799, 65530, 65531, 2**32, 2**64 - 1]), value(rng, depth + 1, True))
    if k == 7: return rng.choice([tag(rng, 0, text(rng)), tag(rng, 1, integer(rng, rng.randrange(2**31))), tag(rng, 100, integer(rng, -5)), tag(rng, 32, text(rng)),
                                  tag(rng, 2, bstr(rng)), tag(rng, 3, bstr(rng)), tag(rng, 24, bstr(rng)), tag(rng, 36, text(rng)), tag(rng, 36, bstr(rng)), tag(rng, 1004, text(rng)),
                                  tag(rng, 257, text(rng)), tag(rng, 63, bstr(rng)), tag(rng, 37, bstr(rng, raw(rng, 16))), tag(rng, 1, b'\xf9\x3c\x00')])
    if k == 8: return decimal(rng)
    m = rng.randrange(4)
    if k < 12: return seq(rng, 4, [value(rng, depth + 1) for _ in range(m)], m, rng.randrange(3) == 0)
    return seq(rng, 5, [integer(rng) + value(rng, depth + 1) for _ in range(m)], m, rng.randrange(3) == 0)

def decimal(rng, t=None, mant=None):
    t = rng.choice([4, 4, 5]) if t is None else t
    if mant is None:
        mant = rng.choice([integer(rng, rng.randrange(-2**63, 2**63)), integer(rng, rng.randrange(100)), tag(rng, rng.choice([2, 3]), bstr(rng, raw(rng, rng.randrange(10))))])
    x = seq(rng, 4, [integer(rng, rng.choice([-2, 0, 3, -2**63, 2**63 - 1, rng.randrange(-300, 300)])), mant], 2, rng.randrange(4) == 0)
    return tag(rng, t, x) if t else x

def damage(rng, b):
    k = rng.randrange(4)
    if not b: return b
    if k == 0: return b[:rng.randrange(len(b))]
    i = rng.randrange(len(b))
    if k == 1: return b[:i] + bytes([rng.randrange(256)]) + b[i + 1:]
    if k == 2: return b[:i] + bytes([b[i] ^ 1 << rng.randrange(8)]) + b[i + 1:]
    return b[:i] + bytes([rng.randrange(256)]) + b[i:]

def message(rng, entries, indef=None):
    """A map of encoded (label, value) pairs that fits 64 bytes."""
    indef = rng.randrange(3) == 0 if indef is None else indef
    while True:
        b = seq(rng, 5, [x + y for x, y in entries], len(entries), indef)
        if len(b) <= 64: return b
        entries = entries[1:] if len(entries) > 1 else [(entries[0][0][:9], b'\x05')]

# Left out on purpose: an entered array announcing 65534 members (see the notes of contract.json).
def samples(rng):
    fixed = [
        (0, b''), (0, b'\x60'), (0, b'\x61a'), (0, b'\x61'), (0, b'\x78\x01a'), (0, b'\x78\x3e' + b'x' * 62), (0, b'\x78\x3f' + b'x' * 62), (0, b'\x7b' + b'\xff' * 8), (0, b'\x7a\xff\xff\xff\xffab'),
        (0, b'\x7f\x61a\xff'), (0, b'\x41a'), (0, b'\xff'), (0, b'\x7c'), (0, b'\xc0\x61a'), (0, b'\xc6\x61a'), (0, b'\xd8\x20\x61a'), (0, b'\xc6\xc0\x61a'), (0, b'\xc0\xc6\x61a'),
        (0, b'\xc6' * 4 + b'\x61a'), (0, b'\xc6' * 5 + b'\x61a'), (0, b'\xdb' + b'\xff' * 8 + b'\x61a'), (0, b'\xa1\x01\x61a'), (0, b'\x81\x61a'), (0, b'\xc1\x61a'), (0, b'\xc4\x82\x01\x02'), (0, b'\xc4\x61a'),
        (0, b'\xf8\x00'), (0, b'\xf6'), (0, b'\xfb' + bytes(8)), (0, b'\x3b' + b'\xff' * 8), (0, b'\x1f'), (0, b'\xdf\x61a'),
        (1, b''), (1, b'\x80'), (1, b'\x80\x61a'), (1, b'\x81\x61a\x01'), (1, b'\x9f\xff'), (1, b'\x9f\x61a\xff\x01'), (1, b'\x9f\x61a'), (1, b'\x9f\x61a\x1c'), (1, b'\x82\x61a\x61b'), (1, b'\x81'), (1, b'\xa1\x01\x61a'),
        (1, b'\x81\xd9\x01\x01\x61a'), (1, b'\x9a\x00\x01\x00\x00\x61a'),
        (2, b'\xa1\x01\x61a'), (2, b'\xa1\x61a\x61b'), (2, b'\xa1\x41a\x61b\x05'), (2, b'\xa1\x81\x01\x61b'), (2, b'\xa1\x61a'), (2, b'\xbf\x01\x61a\xff'), (2, b'\xbf\x01\x61a\x02'), (2, b'\xa0\x61a'), (2, b'\xbf\xff'), (2, b'\x61a'),
        (2, b'\xa1\x3b' + b'\xff' * 8 + b'\x61a'), (2, b'\xa1\xf4\x61a'), (2, b'\xb9\x7f\xff\x01\x61a'), (2, b'\xb9\x80\x00\x01\x61a'), (2, b'\xa1\x01\x01'),
    ]
    for k in range(200):
        if k < len(fixed): inside, b = fixed[k]
        else:
            inside = rng.randrange(3)
            v = text(rng, raw(rng, rng.choice([0, 1, 5, 23, 24, 40]))) if rng.randrange(5) else value(rng)
            if rng.randrange(5) == 0: v = tag(rng, rng.choice([6, 55799, 65535, 0, 32, 36, 2]), v)
            m = rng.randrange(1, 4); more = [value(rng) for _ in range(m - 1)]; indef = rng.randrange(3) == 0
            if inside == 0: b = v + b''.join(more)
            elif inside == 1: b = seq(rng, 4, [v] + more, m, indef)
            else: b = seq(rng, 5, [rng.choice([integer, text, bstr])(rng) + x for x in [v] + more], m, indef)
            if k % 5 == 0: b = damage(rng, b)
            b = b[:64]
        skip = 0 if k < len(fixed) else rng.choice([0, 0, 1, 1, 2, 3, 5, 9, 255])
        yield [len(b), inside, skip], [b, raw(rng, 16)]
