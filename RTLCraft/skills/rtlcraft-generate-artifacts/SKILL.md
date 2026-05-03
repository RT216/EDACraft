---
name: rtlcraft-generate-artifacts
description: This skill should be used when the user asks to generate Verilog, SystemVerilog, linted RTL, UVM, pyUVM, cocotb, VIP, RAL register models, testbench files, or final deliverables from a RTLCraft design.
version: 0.1.0
---

# RTLCraft Artifact Generation Workflow

Use this skill when producing downstream artifacts from RTLCraft Python designs.

## Workflow

1. Confirm the RTLCraft Python model simulates correctly, unless the user explicitly asks for draft artifacts.
2. Emit Verilog/SystemVerilog from the design AST.
3. Run RTLCraft lint where appropriate and fix or report issues.
4. Generate optional verification artifacts only when requested.
5. State exactly which generators ran and which external tools did not run.

## Generators

Use the emitters available in RTLCraft:

- RTL: `VerilogEmitter().emit(...)`, `VerilogEmitter().emit_design(...)`, `VerilogEmitter().emit_with_lint(...)`.
- Lint: `VerilogLinter().lint(...)`.
- SystemVerilog UVM: `UVMEmitter().emit_full_testbench(...)`.
- cocotb: `CocotbEmitter().emit_test(...)`, `CocotbEmitter().emit_makefile(...)`, `CocotbEmitter().emit_full_cocotb(...)`.
- Python UVM transpilation: `PyUVMEmitter().emit(...)`.
- VIP and RAL: APB/AXI emitters and register model generation in RTLCraft.

## Reporting Rules

- Do not call generated RTL “synthesis-clean” unless synthesis actually ran.
- Do not call generated testbenches “simulator-verified” unless an external simulator actually ran.
- When writing generated files, keep outputs in a user-approved project location and avoid overwriting user files without checking.
- Prefer deterministic generation from the current Python design over hand-editing generated artifacts.

## References

- `${CLAUDE_PLUGIN_ROOT}/rtlgen/codegen.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/lint.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/uvmgen.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/pyuvmgen.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/cocotbgen.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/uvmvip.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/regmodel.py`
