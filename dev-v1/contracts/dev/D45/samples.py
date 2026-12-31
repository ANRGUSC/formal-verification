import struct
A2 = 0xff4e24dd418f5433
M = 2**64


def samples(rng):
    def seeded():
        return rng.randrange(M), rng.randrange(M), 1 + rng.randrange(A2 - 2)

    def rejected():  # y = c gives the number 0, which is always rejected
        x, _, c = seeded()
        return x, c, c

    def rejected_twice():  # also makes the next digit equal to the next carry
        while True:
            x = rng.randrange(M)
            c = -(A2 * x) % (M + 1)
            if c < A2:
                return x, c, c

    def first(r):  # the first number is r
        x, _, c = seeded()
        return x, c ^ r, c

    out = [(0, 0, 1), (1, 0, 0), (M - 1, M - 1, A2 - 1), (M - 1, M - 1, M - 1), (0, M - 1, 0)]
    for k in range(52):  # both ends of the range of numbers for each letter, at 64 and at 32 bits
        out.append(first(-(-k * M // 52)))
        out.append(first(-(-(k + 1) * 2**32 // 52) - 1))
    out += [rejected() for _ in range(15)] + [rejected_twice() for _ in range(15)]
    while len(out) < 200:
        out.append(seeded())
    for s in out:
        yield [], [struct.pack("<3Q", *s), bytes([rng.randrange(256)])]
