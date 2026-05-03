---
name: rtlcraft-components-protocols
description: This skill should be used when the user asks which RTLCraft component, primitive, FIFO, FSM, RAM wrapper, pipeline helper, handshake primitive, AXI, APB, AHB, Wishbone, or protocol bundle to use.
version: 0.1.0
---

# RTLCraft Components and Protocols

Use this skill to choose existing RTLCraft building blocks before creating new RTL.

## Component Selection

Prefer these RTLCraft library components when they match the task:

- Control and buffering: `FSM`, `SyncFIFO`, `AsyncFIFO`, `RoundRobinArbiter`.
- Encoders and datapath helpers: `Decoder`, `PriorityEncoder`, `BarrelShifter`, `LFSR`, `CRC`, `Divider`.
- Memories: `SinglePortRAM`, `SimpleDualPortRAM`.
- Pipelines: `Pipeline`, `Handshake`, `StageContext`, `ShiftReg`, `ValidPipe`, `DebugProbe`.
- Protocols: `AXI4`, `AXI4Lite`, `AXI4Stream`, `APB`, `AHBLite`, `Wishbone`, `Bundle`.

## Usage Rules

- Match the primitive to the hardware contract before coding: latency, back-pressure, burst behavior, reset behavior, and data width.
- Use existing protocol bundles for bus-facing modules instead of hand-declaring every signal.
- Use `Bundle.flip()` and `Bundle.connect()` when direction reversal or automatic signal mapping is appropriate.
- For valid/ready designs, verify both transfer timing and payload stability under back-pressure.
- For RAMs and FIFOs, define read/write collision behavior explicitly in tests or expected behavior.

## References

- `${CLAUDE_PLUGIN_ROOT}/rtlgen/lib.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/protocols.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/ram.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/pipeline.py`
- `${CLAUDE_PLUGIN_ROOT}/skills/fundamentals/SKILL.md`
