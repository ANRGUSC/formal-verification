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

# Left out on purpose: the inputs on which the original looks wrong, listed in the notes of contract.json.
BAD = b'\x3b' + b'\xff' * 8                                           # -2^64, which has no C type

def samples(rng):
    L = lambda v: head(rng, 0, v) if v >= 0 else head(rng, 1, -1 - v)
    fixed = [
        (1, 1, b''), (1, 1, b'\xa0'), (1, 1, b'\xbf\xff'), (1, 1, b'\xa1\x01\x05'), (1, 1, b'\xbf\x01\x05\xff'), (1, 1, b'\xbf\x01\x05'),
        (1, 1, b'\xa1\x01\x20'), (1, 0, b'\xa1\x01\x05'), (1, 0xfffffffe, b'\xa1\x01\x05'), (1, 1, b'\xa1\x01\xf9\x3c\x00'), (1, 2, b'\xa1\x01\xfb' + bytes(8)),
        (1, 1, b'\xa2\x01\x05\x01\x06'), (2, 1, b'\xa1\x01\x05'), (1, 1, b'\xa1\x01' + BAD), (2, 1, b'\xa2\x01' + BAD + b'\x02\x07'), (2, 1, b'\xa2' + BAD + b'\x05\x02\x07'),
        (2, 1, b'\xa2\x01\x83\x01' + BAD + b'\x03\x02\x07'), (1, 1, b'\x81\x01'), (1, 1, b'\x05'), (1, 1, b'\xd9\xd9\xf7\xa1\x01\x05'), (1, 1, b'\xc4\xa1\x01\x05'),
        (1, 1, b'\xff'), (1, 1, b'\xa1\x01'), (1, 1, b'\xa1\x01\xff'), (1, 1, b'\xa1\x01\x1c'), (2, 1, b'\xa2\x01\x1f\x02\x07'), (2, 1, b'\xa2\x01\xf8\x10\x02\x07'),
        (1, 1, b'\xa2\x01\x05\x81\x02\x06'), (2, 1, b'\xa2\x01\x7f\x61a\xff\x02\x07'), (2, 1, b'\xa2\x01\x5b' + b'\xff' * 8 + b'\x02\x07'), (2, 1, b'\xa2\x01\x7a\xff\xff\xff\xff\x02\x07'),
        (2, 1, b'\xa2\x01' + b'\xc6' * 5 + b'\x05\x02\x07'), (1, 1, b'\xa2\x01' + b'\xc6' * 5 + b'\x05\x02\x07'), (2, 1, b'\xa2\x01' + b'\xc6' * 5 + b'\x82\x05\x06\x02\x07'),
        (2, 1, b'\xa2\x01' + b'\x81' * 33 + b'\x05\x02\x07'), (2, 1, b'\xa2\x01' + b'\x81' * 34 + b'\x05\x02\x07'), (2, 1, b'\xa2\x01' + b'\x81' * 35 + b'\x05\x02\x07'), (2, 1, b'\xa2\x01' + b'\x9f' * 28 + b'\xff' * 28 + b'\x02\x07'),
        (2, 1, b'\xa2\x01\xc4\x82' + BAD + b'\x05\x02\x07'), (2, 1, b'\xa2\x01\xc4\x82\x05' + BAD + b'\x02\x07'), (2, 1, b'\xa2\x01\xc4\x82\x05\xc4\x82\x01\x02\x02\x07'), (2, 1, b'\xa2\x01\xc4\x83\x05\x06\x07\x02\x07'),
        (2, 1, b'\xa2\x01\xc1\x1b' + b'\xff' * 8 + b'\x02\x07'), (2, 1, b'\xa2\x01\xc1\xf9\x00\x00\x02\x07'), (2, 1, b'\xa2\x01\xc1\x61a\x02\x07'), (2, 1, b'\xa2\x01\x99\xff\xff\x02\x07'), (2, 1, b'\xa2\x01\xb9\x80\x00\x02\x07'),
        (1, 1, b'\xb9\x80\x00\x01\x05'), (2, 1, b'\xa2\x01\xc4\x80\x02\x07'), (2**63 - 1, 1, b'\xa1\x1b\x7f' + b'\xff' * 7 + b'\x05'), (-2**63, 1, b'\xa1\x3b\x7f' + b'\xff' * 7 + b'\x05'),
        (-1, 1, b'\xa1\x1b' + b'\xff' * 8 + b'\x05'),                    # the uint64 label 2^64 - 1 is not the int64 label -1
        (1, 1, b'\xa1\x01\x1b' + b'\xff' * 8), (1, 1, b'\xa1\x01\xc6\x05'), (1, 1, b'\xa1\x01\xc2\x41\x05'),
        (5, 1, b'\xa5\x01\xda\x00\x01\x00\x00\x00\x02\xda\x00\x01\x00\x01\x00\x03\xda\x00\x01\x00\x02\x00\x04\xda\x00\x01\x00\x03\x00\x05\xda\x00\x01\x00\x04\x09'),
        (4, 1, b'\xa5\x01\xda\x00\x01\x00\x00\x00\x02\xda\x00\x01\x00\x01\x00\x03\xda\x00\x01\x00\x02\x00\x04\xda\x00\x01\x00\x03\x09\x05\xda\x00\x01\x00\x04\x09'),
    ]
    for k in range(200):
        if k < len(fixed): label, types, b = fixed[k]
        else:
            labels = rng.sample([0, 1, 2, 3, -1, -2, 24, 1000, 2**63 - 1, -2**63], rng.randrange(1, 6))
            label = rng.choice(labels) if rng.randrange(6) else 7
            types = rng.choice([1, 1, 1, 1, 3, 0xffffffff, 2, 0])
            entries = [(L(v), rng.choice([integer(rng), integer(rng, rng.randrange(2**64))]) if v == label and rng.randrange(6) else value(rng)) for v in labels]
            if rng.randrange(5) == 0: entries.insert(0, (rng.choice([text, bstr])(rng), value(rng)))
            if rng.randrange(12) == 0: entries.append((L(label), integer(rng)))
            b = message(rng, entries)
            if k % 5 == 0: b = damage(rng, b)[:64]
            elif k % 7 == 0: b = (b + raw(rng, 3))[:64]
        skip = 0 if k < len(fixed) else rng.choice([0, 0, 1, 1, 2, 3, 5, 9, 255])
        yield [len(b), skip, label, types], [b, raw(rng, 12)]
