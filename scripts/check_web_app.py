"""Validate a self-contained Oil Book style single-file HTML web app."""

from __future__ import annotations

import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path


class _AppHTMLParser(HTMLParser):
    """Collect element IDs, buttons, and inline script blocks."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.buttons: list[dict[str, str]] = []
        self.scripts: list[str] = []
        self.has_viewport_meta = False
        self._in_script = False
        self._script_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        if "id" in attr_map and attr_map["id"]:
            self.ids.append(attr_map["id"])
        if tag.lower() == "meta" and attr_map.get("name", "").lower() == "viewport":
            self.has_viewport_meta = True
        if tag.lower() == "button":
            self.buttons.append(attr_map)
        if tag.lower() == "script" and not attr_map.get("src"):
            self._in_script = True
            self._script_buf = []

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "script" and self._in_script:
            self._in_script = False
            self.scripts.append("".join(self._script_buf))
            self._script_buf = []

    def handle_data(self, data: str) -> None:
        if self._in_script:
            self._script_buf.append(data)


def check_html(path: Path) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) for the given single-file HTML path."""
    text = path.read_text(encoding="utf-8")
    parser = _AppHTMLParser()
    parser.feed(text)
    parser.close()

    errors: list[str] = []
    warnings: list[str] = []

    if not parser.has_viewport_meta:
        warnings.append("Missing <meta name='viewport' ...> tag.")

    dup_ids = [item for item, count in Counter(parser.ids).items() if count > 1]
    if dup_ids:
        errors.append(f"Duplicate element IDs found: {', '.join(sorted(dup_ids))}")

    script_text = "\n".join(parser.scripts)
    for fn in ("alert", "confirm", "prompt"):
        if re.search(rf"\b{fn}\s*\(", script_text):
            errors.append(f"Forbidden blocking dialog call `{fn}()` found; use in-page Toast.")

    for btn in parser.buttons:
        onclick = btn.get("onclick", "")
        has_binding = bool(
            onclick
            or btn.get("id")
            or any(k.startswith("data-") for k in btn)
            or btn.get("type") == "submit"
        )
        if not has_binding:
            warnings.append(f"Button without id, data-* attribute, or onclick: {btn}")
        match = re.match(r"^\s*([A-Za-z_$][\w$]*)\s*\(", onclick)
        if match:
            fn_name = match.group(1)
            defined = re.search(
                rf"(function\s+{re.escape(fn_name)}\b|\b{re.escape(fn_name)}\s*=)",
                script_text,
            )
            if not defined:
                errors.append(f"Button onclick calls undefined function `{fn_name}()`.")

    if "localStorage" in script_text and "try" not in script_text:
        warnings.append("localStorage used without visible try/catch block.")

    return errors, warnings


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python check_web_app.py <path-to-html>")
        return 2
    target = Path(sys.argv[1])
    if not target.is_file():
        print(f"[ERROR] File not found: {target}")
        return 2

    errors, warnings = check_html(target)
    for w in warnings:
        print(f"[WARN] {w}")
    for e in errors:
        print(f"[ERROR] {e}")
    if errors:
        return 1
    print(f"[OK] {target.name} passed checks ({len(warnings)} warnings).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
