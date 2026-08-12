# linecount-cli

A small Python CLI that counts code, comment, and blank lines for files with selected extensions. It walks a file or directory, skips hidden path parts, and reports a per-file table or JSON.

## Quick start

Run from the repository root:

```sh
python -m linecount.cli src --ext py,sh
```

Install the console script when the project is packaged:

```sh
python -m pip install .
linecount src --ext py,sh
```

## Options

| Flag | Default | What it does |
| --- | --- | --- |
| `path` | `.` | File or directory to scan. |
| `--ext` | `py,sh` | Comma-separated extensions. A leading dot is optional. |
| `--json` | off | Print a JSON object with `files` and `total` keys. |

Extensions are matched case-insensitively. Leading dots and mixed case are accepted. Unknown extensions count every non-blank line as code. Comment detection is line based and currently supports `#` prefixes for `.py`, `.sh`, and `.bash`.

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Scan finished and at least one file matched. |
| `1` | No files matched the requested extensions. |
| `2` | Bad arguments or a missing path. |

## Sample output

```text
$ python -m linecount.cli src --ext py,sh
file                                   code  comment  blank
src/linecount/counter.py                 61        4     18
src/linecount/cli.py                     70        2     22
------------------------------------------------------------
total                                   131        6     40
```

With `--json`, the same data is printed as an object. The total block is always present, even when only one file is scanned.

## Development

```sh
python -m unittest discover -s tests -v
python -m py_compile linecount/*.py
```

The counter has no third-party dependencies. Tests use temporary directories and do not touch the working tree.
