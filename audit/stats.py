"""Kleine statistiekfuncties zonder externe pakketten."""
import math

def two_prop_z(x1, n1, x2, n2):
    """Tweezijdige z-toets voor twee proporties. Geeft (z, p)."""
    if min(n1, n2) == 0:
        return 0.0, 1.0
    p1, p2 = x1 / n1, x2 / n2
    p = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return 0.0, 1.0
    z = (p1 - p2) / se
    return z, math.erfc(abs(z) / math.sqrt(2))

def wilson(x, n, z=1.96):
    """95%-betrouwbaarheidsinterval voor een proportie (Wilson)."""
    if n == 0:
        return (0.0, 1.0)
    p = x / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))

def median(v):
    s = sorted(v)
    n = len(s)
    if n == 0:
        return 0.0
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2

def mad(v):
    m = median(v)
    return median([abs(x - m) for x in v])
