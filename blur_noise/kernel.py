from __future__ import annotations


def odd_kernel(value: int) -> int:
    kernel = max(1, int(value))
    return kernel if kernel % 2 == 1 else kernel + 1
