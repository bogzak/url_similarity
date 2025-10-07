# Match links

A tiny CLI that, for each URL in the first file, finds the most similar URL in the second file and exports the result to CSV.

## Installation uv
```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
# Windows (PowerShell)
irm https://astral.sh/uv/install.ps1 | iex
```
## Setup the project
```bash
uv venv                     # create .venv
source .venv/bin/activate   # on Windows: .venv\Scripts\activate
uv sync                     # install this package + deps from pyproject
```

## Use the CLI

```bash
uv run match-urls path/to/404_urls.txt path/to/200_urls.txt
```

## Input / Output
- Input files should contain one URL per line.
- Output is a CSV file with two columns: `source_url`, `matched_url`.

## How it works

1. URL normalization (lowercased scheme/host, fragments removed, sorted query, common UTM params removed, trailing slash trimmed).
2. Similarity via `difflib.SequenceMatcher.ratio()` on normalized URLs.
3. Always returns the single best match (top-1) for each source URL.