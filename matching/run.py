from __future__ import annotations

import logging
from pathlib import Path
from typing import Iterable, List

import chardet  # type: ignore

from .cli import build_arg_parser
from .url_matcher import URLMatcher


def _detect_encoding(path: Path) -> str:
    with path.open("rb") as f:
        detected = chardet.detect(f.read()) or {}
    enc = (detected.get("encoding") or "utf-8").lower()
    # некоторые файлы помечаются как ascii — это совместимо с utf-8
    if enc in {"ascii", "utf8"}:
        return "utf-8"
    return enc


def _read_lines(path: Path) -> List[str]:
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")
    encoding = _detect_encoding(path)
    with path.open("r", encoding=encoding, errors="ignore") as f:
        lines = [line.strip() for line in f]
    # фильтруем пустые
    return [ln for ln in lines if ln]


def main(argv: Iterable[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(levelname)s %(name)s: %(message)s",
    )
    log = logging.getLogger("match-urls")

    log.info("Reading input files…")
    urls_left = _read_lines(args.file1)
    urls_right = _read_lines(args.file2)
    log.info("Loaded %d + %d URLs", len(urls_left), len(urls_right))

    matcher = URLMatcher(threshold=args.threshold)
    results = matcher.match(urls_left, urls_right)

    out_path = (args.out_dir / args.out_name).resolve()
    matcher.save_csv(results, out_path)

    log.info("Done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
