import os
from math import gcd, isqrt

BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)

_sieve = bytearray(b"\x01") * 1000
_sieve[0:2] = b"\x00\x00"
for _i in range(2, 32):
    if _sieve[_i]:
        _sieve[_i * _i :: _i] = b"\x00" * len(_sieve[_i * _i :: _i])
SMALL = tuple(i for i in range(1000) if _sieve[i])
# Primorial chunks: one gcd strips many small factors at once.
CHUNKS = []
_acc = 1
for _p in SMALL:
    if _acc.bit_length() > 512:
        CHUNKS.append(_acc)
        _acc = 1
    _acc *= _p
CHUNKS.append(_acc)


def is_prime(n):
    for p in SMALL:
        if p * p > n:
            return True
        if n % p == 0:
            return n == p
        if p > 100:
            break
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard(n):
    if n % 2 == 0:
        return 2
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(256, r - k)):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 256
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def factor(n, out):
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if is_prime(m):
            out[m] = out.get(m, 0) + 1
            continue
        r = isqrt(m)
        if r * r == m:
            stack.append(r)
            stack.append(r)
            continue
        d = pollard(m)
        stack.append(d)
        stack.append(m // d)


def sigma(n):
    fac = {}
    m = n
    for chunk in CHUNKS:
        g = gcd(m, chunk)
        while g > 1:
            for p in SMALL:
                if g % p == 0:
                    e = 0
                    while m % p == 0:
                        m //= p
                        e += 1
                    fac[p] = e
                    while g % p == 0:
                        g //= p
                    if g == 1:
                        break
            if m == 1:
                break
        if m == 1:
            break
    if m > 1:
        factor(m, fac)
    total = 1
    for p, e in fac.items():
        total *= (pow(p, e + 1) - 1) // (p - 1)
    return total


def main():
    names = os.listdir("/input")
    src = "/input/" + names[0]
    with open(src, "rb") as fh:
        data = fh.read().split()
    nums = [int(t) for t in data[1:]]
    cache = {}
    out = []
    for x in nums:
        v = cache.get(x)
        if v is None:
            v = sigma(x)
            cache[x] = v
        out.append(str(v))
    dst = "/output/" + names[0].rsplit(".", 1)[0] + ".out"
    with open(dst, "w") as fh:
        fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
