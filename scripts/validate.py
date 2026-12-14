#!/usr/bin/env python3
"""Static checks for index.html: tag balance, timeline alternation, local refs."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML = ROOT / "index.html"
errors = []


def check(cond, msg):
    if not cond:
        errors.append(msg)


text = HTML.read_text(encoding="utf-8")

# tag balance (void elements like <link>/<img>/<br> excluded by pattern)
for tag in ("div", "span", "li", "ul", "details", "summary", "header", "footer"):
    opens = len(re.findall(rf"<{tag}[\s>]", text))
    closes = text.count(f"</{tag}>")
    check(opens == closes, f"<{tag}> unbalanced: {opens} open vs {closes} close")

# timeline alternation must strictly alternate r, l, r, l, ...
dirs = re.findall(r"direction-([lr])", text)
check(len(dirs) > 0, "no timeline items found")
for i, d in enumerate(dirs):
    expected = "r" if i % 2 == 0 else "l"
    if d != expected:
        errors.append(f"timeline item #{i + 1}: direction-{d}, expected direction-{expected}")
        break

# every timeline item needs flag + time
items = re.findall(r"<li>.*?</li>", text, re.S)
check(len(items) == len(dirs), f"{len(items)} <li> blocks vs {len(dirs)} direction classes")
for i, item in enumerate(items, 1):
    check('class="flag"' in item, f"item #{i}: missing .flag")
    check('class="time"' in item, f"item #{i}: missing .time")

# intro spoiler must stay native <details>, not the old checkbox hack
check("<details" in text and "<summary>" in text, "intro spoiler is not <details>/<summary>")
check("spoiler2" not in text, "old checkbox spoiler hack still present")

# local asset references (HTML href/src and CSS url()) must exist on disk
refs = set(re.findall(r'(?:href|src)="([^"#]+)"', text))
for ref in refs:
    if ref.startswith(("http://", "https://", "data:")):
        continue
    check((ROOT / ref).is_file(), f"missing local file referenced from HTML: {ref}")

css = (ROOT / "css" / "style.css").read_text(encoding="utf-8")
for ref in re.findall(r"url\(['\"]?([^)'\"]+)['\"]?\)", css):
    if ref.startswith(("http://", "https://", "data:")):
        continue
    check((ROOT / "css" / ref).resolve().is_file(), f"missing local file referenced from CSS: {ref}")

if errors:
    print("VALIDATION FAILED:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print(f"OK: {len(items)} timeline items, alternation, tag balance, local refs all good.")
