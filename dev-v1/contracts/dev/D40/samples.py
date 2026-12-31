A = b'./0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
BAD = [0, 45, 58, 64, 91, 96, 123, 127, 128, 255, 61, 43, 32]
def samples(rng):
    b = lambda n: bytes(rng.randrange(256) for _ in range(n))
    for k in range(200):
        s = bytearray(rng.choice(A) for _ in range(4))
        if k < 16: s = bytearray(A[4 * k:4 * k + 4])
        elif k < 16 + 26: s[k % 4] = BAD[(k - 16) % 13]
        elif k < 44: s = bytearray(b'....' if k == 42 else b'zzzz')
        elif k % 4 == 0:
            for j in range(4):
                if rng.random() < .5: s[j] = rng.choice(BAD)
        elif k % 4 == 1: s = bytearray(b(4))
        n = 3 if k % 2 else rng.randrange(3, 33)
        yield [n], [bytes(s), b(n)]
