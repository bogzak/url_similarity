# Match URLs for a site migration

Compare a list of old URLs with a list of proposed destinations. The CLI writes one CSV row per source URL and leaves the destination empty when the closest candidate falls below the similarity threshold.

## Run locally

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run these commands from a terminal.

```sh
git clone https://github.com/bogzak/url_similarity.git
cd url_similarity
uv sync --locked
```

Create `old.txt` and `new.txt` in the project directory with one URL per line. Run `uv run match-urls old.txt new.txt`. The default output is `files/url_matches.csv`. Use `--out-dir` and `--out-name` to change it.

## Example

Put the following two lines in `old.txt`.

```text
https://a.test/x?utm_source=email
https://a.test/y
```

Put only `https://a.test/x` in `new.txt`. Run `uv run match-urls old.txt new.txt --threshold 1 --include-score` for exact matches after normalization.

```csv
source_url,matched_url,similarity
https://a.test/x?utm_source=email,https://a.test/x,1.0
https://a.test/y,,0.9375
```

The first match ignores the tracking parameter. The second row needs manual review. Its score measures string similarity, even though no destination was accepted.

## Choosing a threshold

- The default is `0.6`. A score equal to the threshold qualifies. Use `--threshold 0` to always return the closest candidate, as in earlier versions.
- The default CSV columns are `source_url` and `matched_url`. Add `--include-score` to include `similarity`.
- The matcher lowercases the scheme and host, removes fragments and common UTM parameters, sorts query parameters and trims trailing slashes on non-root paths. It compares normalized strings with `difflib.SequenceMatcher.ratio()`. Ties go to the first candidate in the input file.
- Review each proposed redirect before deployment. The tool works offline and cannot check HTTP status, page content or search intent.

## Tests

```sh
uv run --locked python -m unittest discover -s tests -v
```
