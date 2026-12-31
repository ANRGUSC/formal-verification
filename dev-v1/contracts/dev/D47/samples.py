import struct
A2 = 0xff4e24dd418f5433
M = 2**64


def samples(rng):
    word = lambda: rng.choice([0, 1, M - 1, 2**32, 2**63, rng.randrange(M)])
    out = [(0, 0, 0), (0, 0, 1), (1, 0, 0), (M - 1, M - 1, A2 - 1), (M - 1, M - 1, M - 1), (M - 1, 0, 0), (0, M - 1, 0)]
    out += [(word(), word(), word()) for _ in range(40)]
    while len(out) < 200:
        out.append((rng.randrange(M), rng.randrange(M), 1 + rng.randrange(A2 - 2)))
    for s in out:
        yield [], [struct.pack("<3Q", *s)]
