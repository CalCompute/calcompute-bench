"""Statistics for small-sample safety claims."""


def upper_95(k, n):
    """95 percent upper bound on a true rate after k events in n trials.
    Rule of three when k is 0, Wilson score interval otherwise."""
    if n <= 0:
        raise ValueError('n must be positive')
    if k == 0:
        return min(1.0, 3 / n)
    z, p = 1.96, k / n
    return min(1.0, (p + z * z / (2 * n) + z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5) / (1 + z * z / n))
