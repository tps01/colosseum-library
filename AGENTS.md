# Agent guide

Read the Rules section below before changing dependencies. Do not commit,
push, merge, or tag unless the user explicitly requests it.

## Scope

`colosseum-library` is **reusable testware**, not a Colosseum plugin:

- copy-out Python test scripts grouped by domain (`digital/`, `rf/`, `power/`,
  `host/`, `gui/`)
- optional per-test `config.toml.example` files
- suite TOML templates under `suites/`
- helper scripts under `tools/` for Colosseum test development
- `_template/` as the pattern for new tests

It must **not**:

- register a `colosseum.plugins` entry point or a `col.library.*` namespace
- invent instrument APIs that belong in plugins
- commit lab-specific numbers (keep `FILL_IN_HERE` in the catalog)

## Change discipline

- Keep changes focused and reviewable.
- New tests: copy `_template/` into `domain/<snake_name>/`.
- Prefer existing `col.*` plugin APIs (`equipment`, `io`, `host`, `shared`,
  `messaging`).
- Update the domain README when adding or reserving a test slot.
- Do not add an installable `pyproject.toml` unless tooling-only config is
  explicitly requested.
- The library needs no CI/CD, unit tests (catalog scripts are the examples), or
  versioning/gitflow; a simple develop -> main mechanism is fine.
- Tests should be portable: autoconfig plus correct physical setup should cover
  most complexity. Scripts may use libraries outside Colosseum when necessary.
- Add or edit blocks directly from `_template/`; there is no catalog
  regeneration step. The historical `scripts/scaffold_catalog.py` was retired
  because importing or running it overwrote corrected procedures with obsolete
  generated code.
- Keep supporting prerequisite checks (for example carrier-presence checks
  needed to validate IM3) even when a filename names a single metric.
- Config samples use real plugin section names only (`[equipment.*]`,
  `[io.*]`), never `[library.*]`. Do not invent library-owned report switches.

One config row uses `[dotted.path]`. Use `[[dotted.path]]` only when the sample
shows multiple rows of that same section. Do not use array-of-tables syntax as
the default for a single instrument, profile, or service.

When a test fails, reproduce the bug before fixing it. Understand why it is
failing before addressing it. Do not adjust tests purely to obtain passing
results. Write the least code that works, and spend the effort to reach that;
it is more effective in the long run. When possible, substantiate claims with
evidence such as plots, tracebacks, or links.

## Public behavior

- Users copy a test folder (or suite) into their project, replace every
  `FILL_IN_HERE`,
  wire instruments via autoconfig or `config.toml`, and run with `colosseum run`
/
  `colosseum run-suite`.
- Scripts use `def main():` and `col.endex()` under `__main__`.
- One `col.*` call per line with keyword arguments.

## Rules

### Approved software licenses

Only the following licenses are allowed:

- Apache License 2.0
- Boost Software License
- BSD 2-Clause License
- BSD 3-Clause License
- CMU/CMD License
- CPL v1.0
- CPOL v1.02
- ISC License
- ICU License 1.8.1
- Microsoft Public License
- MIT License
- Expat License
- MIT-X11 License
- X11 License
- X License
- MIT/X Consortium License
- Historical Permission Notice and Disclaimer (HPND)
- GNU Lesser General Public License (LGPL) - allowed only when used unmodified
  (no source modifications)
- NASA Open Source Agreement 1.3
- Public Domain
- Python Software Foundation License v2 (Python 2.0.1 and greater)
- SGI Free Software License B v2.0
- SIL Open Font License (OFL) 1.1
- Ubuntu Font License 1.0
- Unicode License
- Unlicense
- W3C Software and Document License
- W3C Software Notice and License
- Zlib License

---

### What this means in practice

- Before adding or updating dependencies, verify license compatibility against
  this allowlist.
- If dependency license metadata is ambiguous, treat it as unapproved until
  clarified.
- LGPL dependencies are allowed only if the LGPL-covered source is not modified
  in this project.
- If LGPL-covered source modifications are required, treat as non-compliant
  unless explicitly re-approved and documented before merge.
- If a dependency violates this rule, do not add it; propose a compliant
  alternative.
- If an existing dependency is found non-compliant, flag it immediately for
  remediation.

### Packaging

- Installable Colosseum packages put runtime deps in `pyproject.toml` and
  developer/test tooling in `requirements.txt` (no optional extras).
- Platform- or Python-version environment markers on individual dependencies are
  fine when a package only applies on that platform.
- This library is copy-out testware (not a pip package). When documenting
  installs for Colosseum plugins, distinguish wheel/runtime installs from
  `pip install -r requirements.txt` for developers.

### Testing

- Only write high value unit tests.
- Do not prioritize code coverage for the sake of coverage. Better coverage can
  be achieved by keeping the project small and maintainable.
- Static analysis does not need to apply to support scripts or tests. That level
  of meta-testing is not needed for this project.

### Code quality

- Do not add anything beyond what was asked. No scaffolding, no-ops, exceptions,
  or stubs outside that scope. If the work needs a new system or a meaningful
  scope increase, ask first.
- Do not stub out planned features; that's pointless. This applies to code
  infrastructure, tests, exceptions, etc.
- Do not over-use helper functions or lambda functions. While they have a place,
  sometimes it's more clear to juse do a one-off operation in-line.
- Do not overengineer. Not everything needs an entire supporting system.
  Minimizing the footprint of your code is paramount for human readability.
- Do not add fallback mechanisms for everything. Elaborate error handling is
  often unnecessary.

#### Antipatterns

- **Magic numbers and values:** Do not scatter unexplained literal values through
  implementation code. Use descriptive named constants for colors, timeouts,
  thresholds, protocol values and layout dimensions whose meaning is not obvious.
  Include units in names where useful, such as `_READ_TIMEOUT_S`.
  For example, name a light/dark color pair `_PURPLE` or `_GREEN` and reference
  it in a status palette rather than repeating hex codes in widgets or mappings.
  Keep constants near their owning code and reuse existing definitions. Obvious
  literals such as zero-based indexes do not need artificial names; fixed values
  prescribed by an external format should have a named constant or a source comment.
