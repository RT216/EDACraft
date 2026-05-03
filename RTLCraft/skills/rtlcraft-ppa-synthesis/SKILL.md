---
name: rtlcraft-ppa-synthesis
description: This skill should be used when the user asks for RTLCraft PPA, area, timing, logic depth, fanout, dead-signal analysis, toggle analysis, ABC synthesis, BLIF generation, Liberty, LEF, mapped netlists, or hardware optimization metrics.
version: 0.1.0
---

# RTLCraft PPA and Synthesis Workflow

Use this skill for fast architectural PPA feedback and optional synthesis flows.

## Workflow

1. Start with RTLCraft AST-level analysis using `PPAAnalyzer`.
2. Treat AST PPA as directional guidance, not signoff.
3. Preserve before/after metrics when making optimization changes.
4. Generate BLIF or invoke ABC only when the user asks for synthesis-level data.
5. Check external tool availability before running `abc`, Liberty/LEF-dependent analysis, or mapped netlist flows.

## RTLCraft APIs

- Static analysis: `PPAAnalyzer(dut).analyze_static()`.
- Dynamic analysis: `PPAAnalyzer(dut).analyze_dynamic(...)`.
- Optimization guidance: `PPAAnalyzer(dut).suggest_optimizations(...)`.
- Reports: `PPAAnalyzer(dut).report(...)`.
- BLIF: `BLIFEmitter().emit(...)`.
- ABC: `ABCSynthesizer().is_available()`, `ABCSynthesizer().run(...)`, ABC script generation.
- Libraries and netlists: Liberty parsing, LEF parsing, mapped Verilog netlist parsing.

## Optimization Rules

- Optimize only against the metric the user cares about: area, latency, throughput, critical path, fanout, power proxy, or maintainability.
- Rerun simulation after functional RTL changes.
- Do not trade off latency/throughput silently; report interface-visible behavior changes.
- If ABC or library files are unavailable, report the missing dependency and keep analysis at the AST level.

## References

- `${CLAUDE_PLUGIN_ROOT}/rtlgen/ppa.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/blifgen.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/synth.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/liberty.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/lef.py`
- `${CLAUDE_PLUGIN_ROOT}/rtlgen/netlist.py`
- `${CLAUDE_PLUGIN_ROOT}/skills/synthesis/SKILL.md`
