"""Standalone command-line entry point for hardware inventory."""

from __future__ import annotations

import json

from .hardware import detect_hardware


def main() -> int:
    """Print a JSON hardware inventory without contacting the ComfyUI runtime."""
    print(json.dumps(detect_hardware().to_dict(), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
