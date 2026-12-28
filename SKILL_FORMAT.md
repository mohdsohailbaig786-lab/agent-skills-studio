# Skill format

- Use lightweight, separate Python modules in the appropriate member folder. Prefer standard library and offline execution.
- Use only verified free APIs when needed. If zero cost cannot be verified, fail closed or use an offline fallback. Never add a paid route or put keys, private inputs, or binary outputs into Git.
- Start each module with a usage docstring covering purpose, command/example, inputs, outputs, failure behavior, and network requirements. Keep imports free of side effects.
- Include a `selftest()` block and a `--test` entry point under `if __name__ == "__main__":`. Run via `python3 path/to/skill.py --test`. Exercise normal, edge and failure paths; mock external calls and keep self-tests offline, deterministic and secret-free.
- Review one small skill at a time. Record test results, limitations and the commit link before release; keep README as the index.

Reference conventions: [Signal Desk free-only rules](https://github.com/shkshair-create/signal-desk-agent/blob/main/SKILLS.md) and [Signal Desk maintenance and offline checks](https://github.com/shkshair-create/signal-desk-agent/blob/main/SKILLS-2.md). The usage-docstring and `selftest()` naming requirements are Studio conventions.
