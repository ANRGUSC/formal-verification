import json
EDGE = [b'[]', b'{}', b'', b'[', b'{', b' \t\r\n[1, 2.5, "a", true, false, null]\n', b'{"a": 1, "b": {"c": []}, "a": 2}', b'[1,]', b'{"a":1,}',
    b'[1 2]', b'{"a" 1}', b'{a:1}', b'{"a":1 "b"}', b'[01]', b'[-]', b'[-0, -0.0]', b'[1.]', b'[1e]', b'[1e+]', b'[1E-2,3.0e+2]',
    b'[9223372036854775807,-9223372036854775808]', b'[9223372036854775808]', b'[-9223372036854775809]', b'[1e308,1.8e308]', b'[1e999999999999999999999]',
    b'[1e-999999999999999999999]', b'[4.94065645841246e-324,2.470328229206232e-324]', b'[2.2250738585072011e-308]', b'[2.4703282292062328e-324]',
    b'[9007199254740993.0,9007199254740992.99999999]', b'[0.1,0.30000000000000004]', b'["\\u00e9\\u20ac\\ud83d\\ude00"]', b'["\\ud83d"]', b'["\\ude00"]',
    b'["\\ud83d\\u0041"]', b'["\\ud83dx"]', b'["\\"\\\\\\/\\b\\f\\n\\r\\t"]', b'["\\x"]', b'["\\u12g4"]', b'["\\u0000"]', b'{"\\u0000":1}', b'["abc', b'["a\nb"]',
    b'["a\x01b"]', b'["\x1f"]', '["é€😀"]'.encode(), b'["\xc0\x80"]', b'[\xed\xa0\x80]', b'["\xf4\x90\x80\x80"]', b'["\xe2\x82"]', b'\xef\xbb\xbf[]', '[é]'.encode(),
    b'[1]x', b'[1]\xff', b'12\xff', b'true\xff', b'null', b'12', b'"x"', b'nul', b'[truefalse]', b'\0', b'[\0]', b'["a\0b"]', b'[1]\0', b'@', b'}', b']', b',',
    b'[' * 48, b'[' * 24 + b']' * 24, b'[abcdefghijklmnopqrst]', b'[abcdefghijklmnopqrstu]', b'[1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]',
    b'{"a":1,"b":2,"c":3,"d":4,"e":5,"f":6,"g":7}', b'{"a":1,"b":2,"c":3,"d":4,"e":5,"f":6,"g":7,"', b'{"":{"":{"":{"":[]}}}}', b'1\xc3', b'"\\ud800\\u"', b'[1,\n2,\n\n x]']
PAIRS = [(b'["\\u0000"]', 0, 1), (b'["a\\u0000b"]', 16, 1), (b'{"a":1,"b":2,"a":3}', 1, 1), (b'{"a":1,"b":2,"a":3}', 0, 1), (b'["\\u00E9\\uABCD"]', 0, 1),
    (b' \n\xff[]', 0, 1), (b'[1,2', 0, 0), (b'{"a":[nul]}', 0, 0), (b'12\xff', 6, 1), (b'true\xff', 6, 1), (b'[1]x', 2, 1), (b'-7', 12, 1), (b'{"\\u0000":1}', 16, 1), (b'[1,2]', 8, 0)]
def value(rng, d):
    r = rng.randrange(8 if d else 6)
    if r == 0: return str(rng.choice([rng.randrange(10), rng.randrange(-10**6, 10**6), rng.randrange(-2**63, 2**63)]))
    if r == 1: return rng.choice(['%d.%de%d' % (rng.randrange(-99, 100), rng.randrange(10**4), rng.randrange(-330, 310)), repr(rng.random()), '1.5', '-3E7'])
    if r in (2, 3): return json.dumps(''.join(rng.choice('ab"\\/\n\té€😀 ') for _ in range(rng.randrange(5))), ensure_ascii=rng.random() < .3)
    if r in (4, 5): return rng.choice(['true', 'false', 'null'])
    n = rng.randrange(4); sp = rng.choice(['', '', ' ', '\n'])
    if r == 6: return '[' + (',' + sp).join(value(rng, d - 1) for _ in range(n)) + ']'
    return '{' + (sp + ',').join('"%s":%s' % (rng.choice('abc'), value(rng, d - 1)) for _ in range(n)) + '}'
def samples(rng):
    for k in range(200):
        fl, er = rng.randrange(32), 1 if k < 100 else rng.choice([1, 1, 1, 0, 255])
        if k < len(EDGE): t, fl = EDGE[k], [0, 6, 16, 22, 8, 1, 2, 4][rng.randrange(8)] if k % 3 == 0 else 0
        elif k < len(EDGE) + len(PAIRS): t, fl, er = PAIRS[k - len(EDGE)]
        else:
            while True:
                t = value(rng, 3).encode()
                if rng.random() < .7: t = b'[' + t + b']' if rng.random() < .5 else b'{"k": ' + t + b'}'
                if len(t) <= 48: break
            if rng.random() < .35:
                b = bytearray(t); i = rng.randrange(len(b))
                q = rng.randrange(3)
                if q == 0: b[i] = rng.choice(b'",:[]{}\\0e.-u\x00\x80\xff')
                elif q == 1: del b[i]
                else: b = b[:i]
                t = bytes(b)
        yield [len(t), fl, er], [t, bytes(rng.randrange(256) for _ in range(256)), bytes(rng.randrange(256) for _ in range(252))]
