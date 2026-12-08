"""Pure conversion logic (no I/O)."""
from __future__ import annotations

UNITS = ("C", "F", "K")
_ALIASES = {"c": "C", "celsius": "C", "f": "F", "fahrenheit": "F", "k": "K", "kelvin": "K"}
ABSOLUTE_ZERO = {"C": -273.15, "F": -459.67, "K": 0.0}


def normalize_unit(unit: str) -> str:
    key = str(unit).strip().lower().lstrip("°")
    if key not in _ALIASES:
        raise ValueError(f"Unknown unit {unit!r}. Use C, F or K.")
    return _ALIASES[key]


def _to_kelvin(v: float, u: str) -> float:
    return v + 273.15 if u == "C" else (v - 32) * 5 / 9 + 273.15 if u == "F" else v


def _from_kelvin(k: float, u: str) -> float:
    return k - 273.15 if u == "C" else (k - 273.15) * 9 / 5 + 32 if u == "F" else k


def convert(value: float, src: str, dst: str) -> float:
    src, dst = normalize_unit(src), normalize_unit(dst)
    if value < ABSOLUTE_ZERO[src] - 1e-9:
        raise ValueError(f"{value} {src} is below absolute zero ({ABSOLUTE_ZERO[src]} {src}).")
    return float(value) if src == dst else _from_kelvin(_to_kelvin(value, src), dst)


def convert_to_others(value: float, src: str) -> dict:
    src = normalize_unit(src)
    return {u: round(convert(value, src, u), 4) for u in UNITS if u != src}
