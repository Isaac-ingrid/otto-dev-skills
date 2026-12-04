# Deep Module Design Vocabulary

Consult this reference when shaping a new **module**, tightening a noisy **interface**, or picking where a **seam** belongs. Use these terms precisely to keep design choices crisp.

## Core Vocabulary

- **Module**: Any code unit with an interface and implementation (function, class, package, or slice).
- **Interface**: Everything a caller must know—types/signatures plus invariants, ordering constraints, error modes, configuration, and performance assumptions.
- **Depth**: Caller leverage at the interface—high behavior per unit of interface complexity. Shallow wrappers fail the **deletion test** (deleting them removes no complexity or merely passes arguments through).
- **Seam**: The public boundary where behavior can be swapped or tested without reaching into internals. Prefer external public seams over fine-grained private mocks (**one adapter = hypothetical seam; two adapters = real seam**).
- **Adapter**: Concrete component plugging into a seam to satisfy an interface.
- **Leverage**: Callers gain capability across N call sites and M tests without learning internals.
- **Locality**: Maintainers change or verify behavior in one place instead of hunting across scattered callers.

## Designing Testable Modules

1. **Inject dependencies at real seams** rather than hard-coding concrete clients inside leaf functions.
2. **Return computed results where feasible** instead of mutating hidden globals by side effect.
3. **Avoid helper explosion for fake unit isolation**: Do not slice a cohesive workflow into shallow pass-through helpers that destroy **locality** and miss integration bugs between them.
4. **Watch file size limits**: Respect `file-limit` in `AGENTS.md` (default `500` lines existing / `400` lines new); extract genuine deep sub-modules before one file becomes a monolith.
