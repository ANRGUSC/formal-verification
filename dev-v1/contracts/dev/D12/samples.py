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

BAD = b'\x3b' + b'\xff' * 8                                           # -2^64, which has no C type

# Left out on purpose: a map entry found that is an array without tag 4, asked for with a requirement (1 or 2) that allows it.
# The original then reads the exponent from the start of the map and not from the array. The other wrong cases in the notes of contract.json are left out too.
def samples(rng):
    a = lambda x, more=b'': bytes([0xa1 + (more != b'')]) + b'\x61a' + x + more
    big = lambda n, t=2: b'\xc4\x82\x01' + bytes([0xc0 + t]) + n
    fixed = [
        (0, 'a', b''), (0, 'a', b'\xa0'), (0, 'a', a(b'\xc4\x82\x21\x19\x01\x2c')), (2, 'a', a(b'\xc4\x82\x21\x19\x01\x2c')), (1, 'a', a(b'\xc4\x82\x21\x19\x01\x2c')), (0, 'a', a(b'\x82\x21\x03')), (128, 'a', a(b'\x82\x21\x03')),
        (0, 'a', a(b'\xc4\x9f\x21\x03\xff')), (0, 'a', a(b'\xc4\x9f\x21\x03')), (0, 'a', a(b'\xc4\x82\x21')), (0, 'a', a(b'\xc4\x81\x21')), (0, 'a', a(b'\xc4\x80')), (0, 'a', a(b'\xc4\x83\x01\x02\x03')), (0, 'a', a(b'\xc4\x05')), (0, 'a', a(b'\xc4\xa1\x01\x02')),
        (0, 'a', a(big(b'\x40'))), (0, 'a', a(big(b'\x48\x7f' + b'\xff' * 7))), (0, 'a', a(big(b'\x48\x80' + bytes(7)))), (0, 'a', a(big(b'\x4a\x00\x00\x7f' + b'\xff' * 7))), (0, 'a', a(big(b'\x48\x7f' + b'\xff' * 7, 3))), (0, 'a', a(big(b'\x48\x80' + bytes(7), 3))), (0, 'a', a(big(b'\x40', 3))),
        (0, 'a', a(b'\xc5\x82\x21\x03')), (2, 'a', a(b'\xc5\x82\x21\x03')), (0, 'a', a(b'\xc6\xc4\x82\x21\x03')), (128, 'a', a(b'\xc6\xc4\x82\x21\x03')), (130, 'a', a(b'\xc6\xc4\x82\x21\x03')), (129, 'a', a(b'\xc6\xc4\x82\x21\x03')), (1, 'a', a(b'\xc6\x82\x21\x03')), (128, 'a', a(b'\xc4\xc6\x82\x21\x03')),
        (0, 'a', a(b'\xc4\x82\x1b' + b'\xff' * 8 + b'\x03')), (0, 'a', a(b'\xc4\x82\x03\x1b\x80' + bytes(7))), (0, 'a', a(b'\xc4\x82\x03\xc4\x82\x01\x02')), (0, 'a', a(b'\xc4\x82\xc1\x01\x02')), (0, 'a', a(b'\xc4\x82\xc6\x01\xc6\x02')), (0, 'a', a(b'\xc4\x82\x01\xf9\x00\x00')),
        (0, 'a', a(b'\xc4\x82\x01' + BAD)), (0, 'a', a(b'\xc4\x82' + BAD + b'\x01')), (0, 'b', a(b'\xc4\x82' + BAD + b'\x01', b'\x61b\xc4\x82\x01\x02')), (0, 'b', a(b'\xc4\x82\x01' + BAD, b'\x61b\xc4\x82\x01\x02')),
        (0, 'a', a(b'\xc4\x82\x01\x02', b'\x61a\xc4\x82\x01\x02')), (0, 'a', a(b'\xc4\x82\x01\x02', b'\x61b\x1c')), (0, 'a', a(b'\xc4\x82\x01\x02', b'\x61b')), (0, 'c', a(b'\xc4\x82\x01\x02', b'\x61b\x05')), (0, '', b'\xa1\x60\xc4\x82\x01\x02'), (0, 'a', b'\xa1\x41a\xc4\x82\x01\x02'),
        (0, 'a', b'\xa1\x62a\x00\xc4\x82\x01\x02'), (0, 'a', b'\x81\x61a'), (0, 'a', b'\xc4\x82\x01\x02'), (0, 'a', a(b'\x05')), (2, 'a', a(b'\x05')), (1, 'a', a(b'\x61a')), (0, 'a', a(b'\xc4\x82\x3b\x7f' + b'\xff' * 7 + b'\x3b\x7f' + b'\xff' * 7)),
    ]
    for k in range(200):
        if k < len(fixed): req, name, b = fixed[k]; name = name.encode()
        else:
            names = rng.sample([b'', b'a', b'b', b'ab', b'value', b'an_16_byte_label'], rng.randrange(1, 4)); name = rng.choice(names) if rng.randrange(7) else b'x'
            req = rng.choice([0, 0, 0, 2, 128, 130, 1, 129])
            entries = []
            for x in names:
                v = value(rng, 1, True)
                if x == name:
                    kind = rng.randrange(9)
                    v = decimal(rng, 4) if kind < 7 else tag(rng, 6, decimal(rng, 4)) if kind == 7 else decimal(rng, 0) if req % 128 == 0 else integer(rng)
                entries.append((text(rng, x), v))
            if rng.randrange(4) == 0: entries.insert(rng.randrange(len(entries) + 1), (integer(rng), value(rng, 1)))
            b = message(rng, entries)
            if k % 6 == 0: b = damage(rng, b)[:64]
        skip = 0 if k < len(fixed) else rng.choice([0, 0, 1, 1, 2, 3, 5, 9, 255])
        yield [len(b), skip, req], [b, name + b'\0' * rng.randrange(1, 18 - len(name)), raw(rng, 20)]
