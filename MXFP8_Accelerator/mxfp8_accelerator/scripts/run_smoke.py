from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
RTLCRAFT_ROOT = ROOT.parent / "RTLCraft"
for path in (ROOT, RTLCRAFT_ROOT):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from rtlgen import VerilogEmitter  # noqa: E402
from mxfp8_accelerator.rtl.block_dot import MXFP8BlockDot  # noqa: E402
from mxfp8_accelerator.rtl.top import MXFP8AcceleratorTop  # noqa: E402


def main() -> None:
    for module in (MXFP8BlockDot(), MXFP8AcceleratorTop()):
        text = VerilogEmitter().emit_design(module)
        print(f"{module.name}: {len(text)} generated RTL characters")


if __name__ == "__main__":
    main()
