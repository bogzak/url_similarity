from __future__ import annotations

import argparse
from pathlib import Path


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="match-urls",
        description="Match URLs from two text files and save results as CSV.",
    )
    parser.add_argument(
        "file1",type=Path,
        help="Path to file with source URLs (e.g., 404 URLs)."
    )
    parser.add_argument(
        "file2", type=Path,
        help="Path to file with candidate URLs (e.g., 200 URLs)."
    )
    parser.add_argument(
        "-t",
        "--threshold",
        type=float,
        default=0.6,
        help="Minimum similarity in [0..1]. Lower scores leave matched_url blank (default: 0.6).",
    )
    parser.add_argument(
        "--include-score",
        action="store_true",
        help="Add the best similarity score to each CSV row, even below the threshold.",
    )
    parser.add_argument(
        "-o",
        "--out-dir",
        type=Path,
        default=Path("files"),
        help="Output directory (will be created if missing). Default: ./files",
    )
    parser.add_argument(
        "--out-name",
        default="url_matches.csv",
        help='Output filename (default: "url_matches.csv").',
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"],
        help="Logging verbosity.",
    )
    return parser
