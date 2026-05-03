---
name: rtlcraft-verilog-import
description: This skill should be used when the user asks to import, convert, migrate, refactor, or reverse-engineer Verilog or SystemVerilog into RTLCraft Python DSL using VerilogImporter or pyverilog.
version: 0.1.0
---

# RTLCraft Verilog Import Workflow

Use this skill for brown-field RTL ingestion into RTLCraft.

## Workflow

1. Identify the top module, include paths, macro definitions, generated files, and unsupported SystemVerilog constructs before importing.
2. Check whether optional import dependencies such as `pyverilog` and preprocessing tools are available.
3. Use `VerilogImporter` to scan, parse, and emit RTLCraft Python DSL where supported.
4. Re-emit Verilog from the imported Python DSL.
5. Compare structure and behavior against the original RTL using available tests or small directed vectors.
6. Keep unsupported constructs as explicit follow-up items rather than hiding them behind guessed translations.

## Import Guidance

- Prefer importing a small module first, then expand to larger hierarchies.
- Preserve original module names and port names unless the user asks for cleanup.
- Track macros, parameters, signed arithmetic, generate blocks, packed arrays, and interface-like constructs carefully.
- Do not promise full SystemVerilog coverage; actual support depends on `VerilogImporter`, `pyverilog`, and preprocessing.

## References

- `${CLAUDE_PLUGIN_ROOT}/rtlgen/verilog_import.py`
- `${CLAUDE_PLUGIN_ROOT}/README.md`
- `${CLAUDE_PLUGIN_ROOT}/RTLGEN.md`
