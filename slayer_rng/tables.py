from __future__ import annotations

try:
    from tabulate import tabulate
except ImportError as _exc:
    tabulate = None  # type: ignore[assignment]
    TABULATE_IMPORT_ERROR = _exc
else:
    TABULATE_IMPORT_ERROR = None


def require_tabulate(caller_name: str) -> None:
    if tabulate is None:
        raise ImportError(
            f"{caller_name}() requires the 'tabulate' package. "
            "Install it with: pip install tabulate"
        ) from TABULATE_IMPORT_ERROR
