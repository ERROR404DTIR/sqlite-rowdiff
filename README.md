<div align="center">

<img src="assets/flow.svg" alt="sqlite-rowdiff workflow" width="100%">

# sqlite-rowdiff

**Compare table rows across two SQLite databases using primary keys, without modifying either database.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB) ![Dependencies](https://img.shields.io/badge/dependencies-none-16A34A) ![License](https://img.shields.io/badge/license-MIT-8b9cfb)

</div>

## Why it exists

Compare table rows across two SQLite databases using primary keys, without modifying either database. It is designed for local workflows: input stays on your machine, and output is easy to inspect or pass to another program.

## Features

- Compares added, removed and changed records by a primary key.
- Opens both databases in SQLite read-only mode.
- Exports a structured JSON diff for review or automation.
- Refuses ambiguous comparisons when keys or columns do not line up.

## Quick start

Python 3.10 or newer. No third-party packages are required.

```bash
python3 main.py before.db after.db --table users
```

Run `python3 main.py --help` for the complete command reference.

## Tests

```bash
python3 -m unittest discover -s tests -v
python3 main.py --self-test
```

## Project layout

- `main.py` — command-line application.
- `tests/test_main.py` — regression tests using temporary data.
- `assets/flow.svg` — animated workflow graphic.
- `LICENSE` — MIT.

## Contributing

Include a small reproducible fixture with bug reports. Keep changes focused and run the test suite before opening a pull request.

## License

MIT. See [LICENSE](LICENSE).
