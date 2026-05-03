---
name: rtlcraft-design
description: This skill should be used when the user asks to design, implement, modify, or refactor RTL with RTLCraft, rtlgen, Python-to-Verilog, synthesizable Python DSL, counters, ALUs, FIFOs, FSMs, datapaths, protocol adapters, accelerator blocks, or hardware modules.
version: 0.1.0
---

# RTLCraft Design Workflow

Use this skill for green-field RTL design and incremental RTL edits in RTLCraft.

## Workflow

1. Clarify the hardware contract before editing code: ports, widths, reset polarity, clocking, latency, throughput, handshake protocol, and expected corner cases.
2. Implement the design in RTLCraft Python DSL first.
3. Prefer existing RTLCraft primitives and protocol helpers before writing custom logic.
4. Validate behavior with Python simulation before generating Verilog/SystemVerilog.
5. Generate final RTL only after the Python design is stable, unless the user explicitly asks for draft output.

## RTLCraft APIs to Prefer

- Core structure: `Module`, `Input`, `Output`, `Wire`, `Reg`, `Memory`, `Array`, `Parameter`.
- Control/data logic: `If`, `Else`, `Switch`, `Mux`, `Cat`, `Rep`, `Split`, `PadLeft`, `ForGen`, `GenIf`, `StateTransition`.
- Reusable components: `FSM`, `SyncFIFO`, `AsyncFIFO`, `RoundRobinArbiter`, `Decoder`, `PriorityEncoder`, `BarrelShifter`, `LFSR`, `CRC`, `Divider`.
- Pipeline and flow control: `Pipeline`, `Handshake`, `StageContext`, `ShiftReg`, `ValidPipe`.
- Memories and protocols: `SinglePortRAM`, `SimpleDualPortRAM`, `AXI4`, `AXI4Lite`, `AXI4Stream`, `APB`, `AHBLite`, `Wishbone`, `Bundle`.

## Design Rules

- Keep generated hardware synthesizable; avoid Python runtime behavior that cannot map to RTL.
- Use explicit widths for signals and constants when ambiguity affects generated hardware.
- Keep reset and valid/ready behavior consistent across a design.
- For multi-cycle datapaths, document latency in tests or assertions rather than comments in the design code.
- When modifying existing RTLCraft designs, preserve their public interface unless the user requested an interface change.

## References

- `${CLAUDE_PLUGIN_ROOT}/README.md`
- `${CLAUDE_PLUGIN_ROOT}/RTLGEN.md`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/core.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/logic.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/lib.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/pipeline.py`
