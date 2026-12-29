from __future__ import annotations

import csv
import difflib
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Tuple
from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class MatchResult:
    source_url: str
    matched_url: Optional[str]
    similarity: float


class URLMatcher:

    def __init__(self, *, threshold: float = 0.6) -> None:
        if not (0.0 <= threshold <= 1.0):
            raise ValueError("threshold must be in [0.0, 1.0]")
        self.threshold = threshold

    def match(
        self,
        urls_left: Iterable[str],
        urls_right: Iterable[str],
    ) -> List[MatchResult]:
        left = [self._prepare(u) for u in urls_left if u and u.strip()]
        right = [self._prepare(u) for u in urls_right if u and u.strip()]
        if not right:
            raise ValueError("The second file has no URLs — there is nothing to match against.")
        logger.info("Prepared %d left and %d right URLs", len(left), len(right))

        results: List[MatchResult] = []
        for src_raw, src_norm in left:
            best_raw = right[0][0]
            best_score = self._similarity(src_norm, right[0][1])

            for dst_raw, dst_norm in right[1:]:
                score = self._similarity(src_norm, dst_norm)
                if score > best_score:
                    best_score = score
                    best_raw = dst_raw

            target = best_raw if best_score >= self.threshold else None
            results.append(MatchResult(src_raw, target, best_score))

        return results

    def save_csv(
        self,
        results: Iterable[MatchResult],
        out_path: Path,
        *,
        include_score: bool = False,
    ) -> Path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = out_path.with_suffix(out_path.suffix + ".tmp")

        with tmp_path.open("w", newline="", encoding="utf-8") as f:
            fields = ["source_url", "matched_url"]
            if include_score:
                fields.append("similarity")
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for r in results:
                row = {"source_url": r.source_url, "matched_url": r.matched_url}
                if include_score:
                    row["similarity"] = str(r.similarity)
                writer.writerow(row)

        tmp_path.replace(out_path)
        logger.info("Saved CSV to %s", out_path.as_posix())
        return out_path

    def _similarity(self, a: str, b: str) -> float:
        return difflib.SequenceMatcher(None, a, b).ratio()

    def _prepare(self, raw_url: str) -> Tuple[str, str]:
        cleaned = raw_url.strip()
        return cleaned, self._normalize(cleaned)

    def _normalize(self, url: str) -> str:
        utm_keys = {
            "utm_source",
            "utm_medium",
            "utm_campaign",
            "utm_term",
            "utm_content",
            "utm_referrer",
        }
        parsed = urlparse(url)

        scheme = (parsed.scheme or "").lower()
        netloc = (parsed.netloc or "").lower()

        path = parsed.path or ""
        if path.endswith("/") and path != "/":
            path = path.rstrip("/")

        query_items = [(k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True) if k not in utm_keys]
        query = urlencode(sorted(query_items))

        normalized = urlunparse((scheme, netloc, path, "", query, ""))
        return normalized
