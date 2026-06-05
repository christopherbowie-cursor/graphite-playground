# taskflow

A minimal CLI task manager.

> Label-repro docs-only PR: testing review.cursor.com labeling on markdown-only diffs.

## Usage

```bash
python cli.py add "Fix the login bug" --priority high --tags "bug,auth"
python cli.py list --state todo
python cli.py update 1 in_progress
python cli.py show 1
python cli.py stats
python cli.py tag add 1 frontend
python cli.py delete 1
```

## States

Tasks follow this lifecycle: `todo` -> `in_progress` -> `done` -> `archived`

A task can also be `blocked` from any active state.

## Priorities

`low`, `medium` (default), `high`, `critical`

## Running tests

```bash
python -m pytest tests/
```
