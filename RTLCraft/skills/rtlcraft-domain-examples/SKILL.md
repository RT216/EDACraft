---
name: rtlcraft-domain-examples
description: This skill should be used when the user asks to find, reuse, adapt, compare, or learn from existing RTLCraft reference designs, examples, arithmetic datapaths, crypto blocks, codecs, CPU/BOOM, GPGPU, NPU, FSM/control, verification, or synthesis examples.
version: 0.1.0
---

# RTLCraft Domain Examples

Use this skill to locate and reuse existing RTLCraft examples and reference designs.

## Workflow

1. Search existing RTLCraft domain references before inventing a new implementation.
2. Prefer adapting the closest implemented example over writing a new design from scratch.
3. Clearly distinguish implemented references from roadmap or reserved domains.
4. Verify any adapted design with Python simulation before generating artifacts.
5. Do not claim tests, coverage, or signoff for an example unless those checks exist and were run.

## Reference Areas

- Fundamentals and tutorials: standard API usage, components, pipelines, RAMs, and simulation examples.
- Arithmetic: Montgomery multiplication, Karatsuba-style multipliers, SHA3/Keccak, and FP8 ALU examples.
- Cryptography and codec: ChaCha20 and 8b/10b examples where present.
- Control/FSM: traffic-light and matrix/scheduler-style control examples.
- CPU and GPGPU: BOOM-style and SIMT-style reference designs where implemented.
- NPU: neural accelerator/compiler references where implemented under the RTLCraft tree.
- Verification and synthesis: debug and ABC/PPA reference flows.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/skills.md`
- `${CLAUDE_PLUGIN_ROOT}/skills/fundamentals/SKILL.md`
- `${CLAUDE_PLUGIN_ROOT}/skills/arithmetic/SKILL.md`
- `${CLAUDE_PLUGIN_ROOT}/skills/cryptography/SKILL.md`
- `${CLAUDE_PLUGIN_ROOT}/skills/codec/SKILL.md`
- `${CLAUDE_PLUGIN_ROOT}/skills/control/SKILL.md`
- `${CLAUDE_PLUGIN_ROOT}/skills/cpu/SKILL.md`
- `${CLAUDE_PLUGIN_ROOT}/skills/cpu/boom/SKILL.md`
- `${CLAUDE_PLUGIN_ROOT}/skills/gpgpu/SKILL.md`
- `${CLAUDE_PLUGIN_ROOT}/skills/npu/SKILL.md`
- `${CLAUDE_PLUGIN_ROOT}/skills/verification/SKILL.md`
- `${CLAUDE_PLUGIN_ROOT}/skills/synthesis/SKILL.md`
