from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
RTLCRAFT_ROOT = ROOT.parent / "RTLCraft"
for path in (ROOT, RTLCRAFT_ROOT):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from rtlgen import CocotbEmitter, UVMEmitter, VerilogEmitter  # noqa: E402
from mxfp8_accelerator.rtl.top import MXFP8AcceleratorTop  # noqa: E402


def write_files(base_dir: Path, files: dict[str, str]) -> None:
    base_dir.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        out = base_dir / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(content)


def main() -> None:
    top = MXFP8AcceleratorTop()
    rtl_dir = ROOT / "generated" / "rtl"
    uvm_dir = ROOT / "generated" / "uvm"
    cocotb_dir = ROOT / "generated" / "cocotb"
    reports_dir = ROOT / "generated" / "reports"
    rtl_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    verilog = VerilogEmitter().emit_design(top)
    rtl_path = rtl_dir / "MXFP8AcceleratorTop.v"
    rtl_path.write_text(verilog)

    write_files(uvm_dir, UVMEmitter().emit_full_testbench(top))
    write_files(cocotb_dir, CocotbEmitter().emit_full_cocotb(top, [str(rtl_path)]))

    report = "\n".join(
        [
            "MXFP8 artifact generation report",
            "RTL: generated with VerilogEmitter.emit_design(MXFP8AcceleratorTop)",
            "UVM: generated with UVMEmitter.emit_full_testbench(MXFP8AcceleratorTop)",
            "cocotb: generated with CocotbEmitter.emit_full_cocotb(MXFP8AcceleratorTop)",
            "External simulator: not run by this script",
            "Synthesis/PPA: not run by this script",
        ]
    )
    (reports_dir / "artifact_generation.txt").write_text(report + "\n")
    print(rtl_path)
    print(uvm_dir)
    print(cocotb_dir)
    print(reports_dir / "artifact_generation.txt")


if __name__ == "__main__":
    main()
