---
name: rtlcraft-sim-debug
description: This skill should be used when the user asks to simulate, test, debug, trace, inspect waveforms, diagnose assertion failures, use Simulator, use DebugProbe, generate VCD, or validate RTLCraft RTL behavior in Python.
version: 0.1.0
---

# RTLCraft Simulation and Debug Workflow

Use this skill for Python-first verification of RTLCraft designs.

## Workflow

1. Reproduce the behavior in `rtlgen.Simulator` before changing design code.
2. Reduce failures to a minimal directed vector or short sequence.
3. Compare against a simple Python reference model for datapath-heavy logic.
4. Make one design or test change per iteration, then rerun the same reproduction.
5. Generate VCD or debug traces only when scalar checks are not enough.

## Simulator Guidance

Use the simulator APIs available in `${CLAUDE_PLUGIN_ROOT}/rtlgen/sim.py`:

- Reset: `sim.reset(...)`.
- Drive inputs/state: `sim.poke(...)` or `sim.set(...)`.
- Read values: `sim.peek(...)`, `sim.get(...)`, or `sim.get_int(...)`.
- Advance time: `sim.step(...)` or `sim.run(...)`.
- Check results: `sim.assert_eq(...)`.
- Waveforms: `sim.to_vcd(...)` when supported by the scenario.
- Breakpoints: `sim.add_breakpoint(...)` and `sim.run_until_break(...)` when supported.

## DebugProbe Guidance

Use `DebugProbe` for hierarchical or pipeline visibility:

- Locate submodule simulators before inspecting nested state.
- Trace valid/ready, pipeline registers, delayed operands, and memory state around the failing cycle.
- For submodule boundary issues, check whether parent and child sequential updates have an extra cycle of visible delay.

## Verification Rules

- Treat Python simulation as the first verification backend.
- Do not claim external simulator coverage unless an external simulator actually ran.
- For latency-sensitive pipelines, assert both data value and valid timing.
- Keep test vectors deterministic unless the user asks for randomized testing.

## References

- `${CLAUDE_PLUGIN_ROOT}/rtlgen/sim.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/debug.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/pipeline.py`
- `${CLAUDE_PLUGIN_ROOT}/skills/verification/SKILL.md`
