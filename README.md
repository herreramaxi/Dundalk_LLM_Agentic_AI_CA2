# ca2_assignment_2026
CA 2 Assignment

## Project Setup

This project uses `uv` for Python environment and dependency management.

### Prerequisites

- Python 3.10+
- `uv` installed

Install `uv`:

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

---

### Setup

Install all dependencies:

```bash
uv sync
```

Run the project (example):

```bash
uv run python main.py
```

Start Jupyter:

```bash
uv run jupyter notebook
```

---

### Adding Packages

Add a dependency:

```bash
uv add <package-name>
```

Example:

```bash
uv add pandas
```

After pulling changes:

```bash
git pull
uv sync
```

---

### Notes

- Always use `uv run` to execute commands
- Commit `pyproject.toml` and `uv.lock` when adding packages
- If something breaks:

```bash
rm -rf .venv
uv sync
```

