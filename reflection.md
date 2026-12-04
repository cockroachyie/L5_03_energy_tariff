# Reflection: Static Code Analysis Lab

## 1. Which issues were the easiest to fix, and which were the hardest? Why?

**Easiest:** the style and documentation issues: the unused `sys` import, missing docstrings, `%`-formatting, missing blank lines, long lines and trailing whitespace. The tools gave the exact line and rule, and the fix was mechanical, with no risk of changing behaviour.

**Hardest:** the issues that change how the program behaves.
- **`eval()`** was not a one-line swap. `ast.literal_eval()` removes the injection risk, but it still accepts lists and strings, which would crash `compute_bill()` later. It also cannot evaluate the "expression" the prompt asked for (`10+5` fails). The real fix meant deciding what valid input is (a finite, non-negative number), writing a parser for it, and changing the prompt.
- **The `global` statements and bare `except`** in `load_meter_data()` hid a design bug: any load error silently wiped all meter data. Removing `global` and narrowing the `except` was easy. Deciding what the function *should* do on failure (keep the current data and report the error) took more thought.
- **Logic bugs no tool reported** were the hardest to find, because nothing pointed at them. A negative reading produced a negative bill (`-192.50`), and fixing the mutable default argument made the "Readings stored so far" count wrong. I only found these by running the program and reading its output closely.

## 2. Did the static analysis tools report any false positives? If so, describe one example.

There were no strict false positives, but some warnings were lower priority than they looked:
- **W0603 `global-statement`** in `raise_rates()`: for a small script, a few module-level constants changed in one place is not a real bug. The warning points at a design smell rather than incorrect behaviour.
- **C0206 `consider-using-dict-items`** on `flag_spikes()`: the original loop was correct; the warning is about style and a tiny performance gain.

More important were the **false negatives**. Pylint, Flake8 and Bandit all passed code that produced a negative bill, that wiped data on a bad file, and that showed a wrong reading count. Bandit's only finding was `eval`. A clean report does not mean correct code.

## 3. How would you integrate static analysis tools into your actual software development workflow?

- **Locally:** run Flake8 and Pylint in the editor, so problems show as you type, and in a **pre-commit hook** (for example the `pre-commit` framework with `flake8`, `pylint` and `bandit` hooks), so violations are caught before a commit is created.
- **In CI:** run all three tools in a GitHub Actions job on every push and pull request. Fail the build on any Bandit finding of Medium severity or higher, any Flake8 error, or a Pylint score below a threshold such as `--fail-under=9.5`.
- **Shared config:** keep settings in `pyproject.toml` / `.pylintrc` / `.flake8` so every developer and the CI use the same rules. Suppress a rule only for a stated reason (`# pylint: disable=...` with a comment).
- **Pair it with tests:** this lab showed that linters miss logic bugs, so CI should also run unit tests. Tests for negative readings, bad input and a corrupt `meters.json` would have caught what the linters missed.
- **Automate the runs:** this lab's first "after" reports scanned nothing because the file path was typed with curly quotes. Running the tools through a script or CI job, not by hand, avoids that kind of mistake.

## 4. What tangible improvements did you observe in the code quality, readability, or potential robustness after applying the fixes?

- **Measured:** the Pylint score went from **6.14/10 to 10.00/10**, Flake8 from 12 violations to 0, and Bandit from one Medium-severity issue to none.
- **Security:** user input can no longer execute arbitrary code.
- **Correctness:** negative, non-numeric, NaN and infinite readings are rejected, so bills can no longer go negative. The reading count is correct. A missing or corrupt `meters.json` no longer silently erases data.
- **Robustness:** files are always closed, with an explicit UTF-8 encoding. Only expected exceptions are caught, so real bugs are no longer hidden. Importing the module no longer runs the program, which makes it testable.
- **Readability:** every function has a docstring. f-strings and named tier limits (`TIER1_LIMIT`, `TIER2_LIMIT`) replace magic numbers. Flatter `if` chains and the removal of `global` make the data flow easier to follow.
