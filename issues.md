# Static Analysis Issues in energy_system.py

Line numbers refer to the original starter file. All issues below have been fixed in the final `energy_system.py`.

| Issue | Type | Line(s) | Description | Fix Approach |
|---|---|---|---|---|
| Use of `eval()` on user input | Security (High) | 63 | `eval(adjustment)` runs arbitrary Python code built from raw user input (`input()`), allowing code injection. Flagged by both Bandit (B307, Medium severity/High confidence) and Pylint (W0123). | Removed `eval()`. Input is now parsed with `float()` inside `parse_units()`, which rejects anything that is not a plain, finite, non-negative number. |
| Negative readings accepted | Logic bug (High), not flagged by tools | 55, 12–15 | `record_reading("M-03", -50)` was stored without complaint, producing a **negative bill** (`Bill M-03: -192.50`). Meter readings can never be negative. | Added `validate_units()`, which raises `ValueError` for negative, non-numeric, boolean, NaN or infinite values. `record_reading()` calls it; `main()` catches the error and reports the rejected reading. |
| Silent data loss on load | Logic bug (High), not flagged by tools | 41–45 | On any error (missing file, corrupt JSON) `load_meter_data()` replaced all meter data with `{}`, so a bad file silently wiped every in-memory reading. The bare `except` hid the cause. | Catch only `OSError`/`ValueError` (which includes `JSONDecodeError`), validate that the file holds an object of valid readings, and leave the current data untouched on failure. The function now prints the reason and returns `False`. |
| Mutable default argument | Bug risk (Medium) | 12 | `history=[]` is created once and shared across calls, so readings from unrelated callers leak into each other. | Default is now `None`, with a new list created inside the function. |
| Reading count is wrong | Logic bug (Medium), not flagged by tools | 53–56 | `main()` printed "Readings stored so far" using only the history list from the last call. With the shared default it was accidentally correct; after fixing the default it always printed 1. | `main()` creates one history list and passes it to every `record_reading()` call. |
| Misleading "expression" prompt | Logic bug (Medium), not flagged by tools | 62 | The prompt asked for "an expression", but the safe replacement (`ast.literal_eval`) cannot evaluate `10+5` and silently turned it into 0. Values like `[1]` or `"abc"` would also have crashed `compute_bill()` later. | Prompt changed to "Extra units for M-01". Invalid input is reported to the user and replaced with 0, instead of being dropped without a message. |
| Bare `except:` clause | Error handling (Medium) | 44 | Catches every exception, including `KeyboardInterrupt` and `SystemExit`, which hides real bugs. Flagged by Pylint (W0702) and Flake8 (E722). | Catch only the specific exceptions that can occur (`OSError`, `ValueError`). |
| Use of `global` statement | Code smell (Medium) | 27, 40 | Functions rebound module-level names via `global` (W0603), which makes the code harder to test and reason about. | Rates are kept in a `RATES` dict that is updated in place. `meters` is updated with `clear()`/`update()`, so no `global` statement is needed. |
| Files opened without `with` / explicit encoding | Reliability (Medium) | 42, 48 | `open()` was called without a context manager, so handles could leak on error (R1732), and without an explicit encoding (W1514). | All file I/O uses `with open(path, mode, encoding="utf-8")`. |
| Unbounded rate changes | Robustness (Low) | 26–30 | `raise_rates()` accepted any percent; -100 or less makes rates zero or negative, and repeated float multiplication drifts. | Reject `percent <= -100` and round the new rates to 4 decimal places. |
| Unused import `sys` | Code quality (Low) | 2 | `sys` was imported but never used (W0611 / F401). | Removed the import. |
| Missing docstrings | Documentation (Low) | 1, 12, 17, 26, 32, 39, 47, 52 | The module and every function lacked docstrings (C0114/C0116). | Added a module docstring and a docstring to every function. |
| Old-style string formatting | Style (Low) | 59, 60, 66 | `%`-style formatting was used instead of f-strings (C0209). | Converted to f-strings. |
| PEP 8 formatting violations | Style (Low) | 12, 17, 24, 26, 32, 39, 47, 52, 62, 68 | Missing blank lines between definitions (E302/E305) and lines over 79 characters (E501). Later edits also left whitespace on blank lines (C0303/W293) and no final newline (C0304/W292). | Added the blank lines, wrapped long lines, stripped trailing whitespace and added a final newline. |
| Unnecessary `elif` after `return` | Code smell (Low) | 21 | An `elif`/`else` followed a `return`, which is redundant (R1705). | Replaced with plain `if` statements. Tier limits are now named constants (`TIER1_LIMIT`, `TIER2_LIMIT`). |
| Dict iteration without `.items()` | Code smell (Low) | 34–35 | `for m in meters: meters[m]` looks each key up again (C0206). | Iterate with `meters.items()` in a list comprehension. |
| Code runs on import | Code smell (Low) | 68 | `main()` ran at import time, so importing the module for testing triggered the prompt and file writes. | Wrapped the call in `if __name__ == "__main__":`. |

## Summary
- **High severity:** 3 (eval injection, negative readings, silent data loss on load)
- **Medium severity:** 6 (mutable default, wrong reading count, misleading prompt, bare except, global state, unsafe file handling)
- **Low severity:** 8 (rate validation, unused import, docstrings, string formatting, PEP 8, redundant elif, dict iteration, main guard)

## Scores

| Tool | Before | After |
|---|---|---|
| Pylint | 6.14/10 (22 messages) | **10.00/10** (0 messages) |
| Flake8 | 12 violations | 0 |
| Bandit | 1 Medium (B307 `eval`) | No issues |

Reports are in `static_analysis_before/` and `static_analysis_after/`.

> Note: the first set of "after" reports was generated on a mis-quoted path (`“Lab 5”/energy_system.py`). The shell split it at the spaces, so no tool actually scanned the file. The reports were regenerated by running the tools from inside the lab folder.
