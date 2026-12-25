# Slop catalog

Each type has a tell and a **keep** test. Apply the keep test before recording a finding.

| Type | Tell | Keep when |
| --- | --- | --- |
| `noop-wrapper` | A function, class or hook that only forwards its arguments | It is the seam for a mock, a vendor swap in progress, or a published name |
| `echo-comment` | The comment repeats the line below it, or narrates an edit ("now uses the new API") | It gives a reason, a constraint, a link, or public API docs |
| `fake-legacy` | "Backwards compatible" aliases, shims or old formats | Stored data, an older client or a published version still uses it |
| `impossible-case` | A guard for a state the types or the only caller rule out | The value crosses a trust boundary: network, disk, user input, `any` |
| `swallowed-error` | A catch that logs, returns a default and carries on | The fallback is the documented behavior. Otherwise it is often a **real bug** |
| `fake-fallback` | Placeholder, mock or default data standing in for a failure | It is labelled in the UI, or lives only in tests and demos |
| `copied-logic` | The same rule written in two or more places, often with small differences | The copies are meant to change separately. Differences between copies may be **real bugs** |
| `one-use-abstraction` | A factory, interface, option or generic with one implementation or one value | A second use exists in config, a plugin or another package |
| `dead-code` | Nothing reaches the file, export, branch, flag or dependency | The caller map reaches it |
| `cant-fail-test` | Asserts a constant, a mock's own return value, or nothing | It is a smoke test whose failure mode is a throw. Record it here for the count; removing it is `test-suite-prune`'s job |
| `duplicate-dependency` | Two packages for one job, or a package for one line of standard library | One is a peer requirement |
| `leftover` | Debug logs, scratch scripts, stale TODOs, plan or summary files from an agent session | A script, a doc or a person uses it |
