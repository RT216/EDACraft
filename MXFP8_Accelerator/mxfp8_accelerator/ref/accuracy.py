from __future__ import annotations

from dataclasses import dataclass
from statistics import mean
from typing import Iterable, Sequence

from .fp32_bits import bits_to_float, ulp_distance


@dataclass(frozen=True)
class ErrorStats:
    max_relative_error: float
    mean_relative_error: float
    p99_relative_error: float
    max_absolute_error: float
    max_ulp_error: int
    samples: int


def relative_error(actual: float, reference: float, floor: float = 1e-6) -> float:
    return abs(actual - reference) / max(abs(reference), floor)


def summarize_float_errors(actual: Sequence[float], reference: Sequence[float], floor: float = 1e-6) -> ErrorStats:
    if len(actual) != len(reference):
        raise ValueError("actual/reference lengths differ")
    if not actual:
        return ErrorStats(0.0, 0.0, 0.0, 0.0, 0, 0)
    rel = [relative_error(a, r, floor) for a, r in zip(actual, reference, strict=True)]
    abs_err = [abs(a - r) for a, r in zip(actual, reference, strict=True)]
    rel_sorted = sorted(rel)
    p99_idx = min(len(rel_sorted) - 1, int(0.99 * (len(rel_sorted) - 1)))
    return ErrorStats(max(rel), mean(rel), rel_sorted[p99_idx], max(abs_err), 0, len(actual))


def summarize_fp32_bit_errors(actual_bits: Sequence[int], reference_bits: Sequence[int], floor: float = 1e-6) -> ErrorStats:
    actual = [bits_to_float(bits) for bits in actual_bits]
    reference = [bits_to_float(bits) for bits in reference_bits]
    stats = summarize_float_errors(actual, reference, floor)
    max_ulp = max((ulp_distance(a, r) for a, r in zip(actual_bits, reference_bits, strict=True)), default=0)
    return ErrorStats(
        max_relative_error=stats.max_relative_error,
        mean_relative_error=stats.mean_relative_error,
        p99_relative_error=stats.p99_relative_error,
        max_absolute_error=stats.max_absolute_error,
        max_ulp_error=max_ulp,
        samples=stats.samples,
    )


def format_error_stats(stats: ErrorStats) -> str:
    return (
        f"samples={stats.samples} "
        f"max_rel={stats.max_relative_error:.6g} "
        f"mean_rel={stats.mean_relative_error:.6g} "
        f"p99_rel={stats.p99_relative_error:.6g} "
        f"max_abs={stats.max_absolute_error:.6g} "
        f"max_ulp={stats.max_ulp_error}"
    )
