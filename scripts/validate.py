#!/usr/bin/env python3
"""Static checks for index.html: markup, timeline structure and order, links, refs, digits."""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
HTML = ROOT / "index.html"

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr"}
MONTHS = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
          "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]
SEASONS = {"بهار": 0, "تابستان": 3, "پاییز": 6, "زمستان": 9}
DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
NUM = r"[0-9۰-۹٠-٩]+"
PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

errors = []
notes = []


def check(cond, msg):
    if not cond:
        errors.append(msg)


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.ids = {}
        self.refs = []
        self.blank = []
        self.imgs = []
        self.items = []
        self.times = []
        self.texts = []
        self.headings = []
        self.html_attrs = {}
        self.cur = None
        self.time_level = None
        self.time_line = 0
        self.time_text = []

    def handle_starttag(self, tag, attrs):
        line = self.getpos()[0]
        a = dict(attrs)
        if tag == "html":
            self.html_attrs = a
        if tag not in VOID:
            self.stack.append((tag, line))
        if "id" in a:
            self.ids.setdefault(a["id"], []).append(line)
        for name in ("href", "src"):
            if a.get(name):
                self.refs.append((a[name], line))
        if tag == "a" and a.get("target") == "_blank":
            self.blank.append((a.get("rel", ""), line))
        if tag == "img":
            self.imgs.append((a.get("alt"), line))
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.headings.append((int(tag[1]), line))

        classes = a.get("class", "").split()
        if tag == "li":
            self.cur = {"line": line, "dir": None, "flag": 0,
                        "time": 0, "hexa": 0, "wrapper": 0}
        elif self.cur is not None:
            if "direction-r" in classes:
                self.cur["dir"] = "r"
            if "direction-l" in classes:
                self.cur["dir"] = "l"
            if "flag" in classes:
                self.cur["flag"] += 1
            if "time" in classes:
                self.cur["time"] += 1
            if "hexa" in classes:
                self.cur["hexa"] += 1
            if "flag-wrapper" in classes:
                self.cur["wrapper"] += 1

        if tag == "span" and "time" in classes:
            self.time_level = len(self.stack)
            self.time_line = line
            self.time_text = []

    def handle_endtag(self, tag):
        line = self.getpos()[0]
        if tag in VOID:
            return
        if not self.stack:
            errors.append(f"line {line}: </{tag}> with no open tag")
            return
        open_tag, open_line = self.stack.pop()
        if open_tag != tag:
            errors.append(f"line {line}: </{tag}> closes <{open_tag}> opened at line {open_line}")
        if tag == "span" and self.time_level is not None and len(self.stack) == self.time_level - 1:
            self.times.append((" ".join(self.time_text).strip(), self.time_line))
            self.time_level = None
        if tag == "li" and self.cur is not None:
            self.items.append(self.cur)
            self.cur = None

    def handle_data(self, data):
        if self.time_level is not None:
            self.time_text.append(data)
        if data.strip():
            self.texts.append((data, self.getpos()[0]))


def date_range(label):
    """Approximate Jalali (start, end) as fractional years, or None if unparseable."""
    s = label.strip()
    nums = re.findall(NUM, s)
    if not nums:
        return None
    vals = [int(n.translate(DIGITS)) for n in nums]
    year = next((v for v in vals if v > 1200), None)
    if year is None:
        short = [v for v in vals if 0 <= v <= 99]
        if not short:
            return None
        year = 1300 + short[-1]
    if "نوروز" in s:
        return year, year + 1 / 12
    if "ولنتاین" in s:
        return year + 10 / 12, year + 11 / 12
    month = next((i for i, name in enumerate(MONTHS) if name in s), None)
    if month is None:
        month = next((start for season, start in SEASONS.items() if season in s), None)
    if month is None:
        return year, year + 1
    day_match = re.search(rf"({NUM})\s+(?:{'|'.join(MONTHS)})", s)
    day = int(day_match.group(1).translate(DIGITS)) if day_match else None
    start = year + month / 12 + ((day - 1) / 372 if day else 0)
    return start, start + (1 / 372 if day else 1 / 12)


def digit_scripts(token):
    scripts = set()
    for ch in token:
        if ch in PERSIAN_DIGITS:
            scripts.add("persian")
        elif ch in ARABIC_DIGITS:
            scripts.add("arabic")
        elif ch.isdigit():
            scripts.add("latin")
    return scripts


text = HTML.read_text(encoding="utf-8")
page = Page()
page.feed(text)
page.close()

for tag, line in page.stack:
    errors.append(f"line {line}: <{tag}> never closed")

for ident, lines in page.ids.items():
    check(len(lines) == 1, f"duplicate id {ident!r} on lines {lines}")

for ref, line in page.refs:
    parts = urlsplit(ref)
    if ref.startswith("#"):
        check(ref[1:] in page.ids, f"line {line}: fragment {ref} has no target id")
    elif parts.scheme in ("http", "https"):
        check(parts.netloc, f"line {line}: malformed URL {ref}")
        check(parts.scheme != "http", f"line {line}: insecure http link {ref}")
    elif parts.scheme in ("mailto", "tel", "data", "javascript"):
        continue
    elif ref.startswith("//"):
        check(False, f"line {line}: protocol-relative URL {ref}")
    elif parts.path:
        check((ROOT / parts.path).is_file(), f"line {line}: missing local file {parts.path}")
        if parts.fragment and parts.path == HTML.name:
            check(parts.fragment in page.ids,
                  f"line {line}: fragment #{parts.fragment} has no target id")

for rel, line in page.blank:
    rels = rel.split()
    check("noopener" in rels or "noreferrer" in rels,
          f"line {line}: target=_blank link without noopener/noreferrer")

for alt, line in page.imgs:
    check(alt is not None, f"line {line}: <img> without alt")

check(page.html_attrs.get("lang"), "html element has no lang")
check(page.html_attrs.get("dir") == "rtl", "html element is not dir=rtl")

levels = page.headings
check(sum(1 for lvl, _ in levels if lvl == 1) == 1, "expected exactly one h1")
for (prev, prev_line), (cur, cur_line) in zip(levels, levels[1:]):
    check(cur <= prev + 1,
          f"line {cur_line}: heading level jumps h{prev} (line {prev_line}) -> h{cur}")

check(page.items, "no timeline items found")
dirs = []
for i, item in enumerate(page.items, 1):
    where = f"item #{i} (line {item['line']})"
    check(item["dir"] in ("l", "r"), f"{where}: missing direction class")
    check(item["flag"] == 1, f"{where}: expected exactly one .flag")
    check(item["time"] == 1, f"{where}: expected exactly one .time")
    check(item["hexa"] == 1, f"{where}: expected exactly one .hexa")
    check(item["wrapper"] == 1, f"{where}: expected exactly one .flag-wrapper")
    dirs.append(item["dir"])
for i, direction in enumerate(dirs, 1):
    expected = "r" if i % 2 == 1 else "l"
    check(direction == expected,
          f"item #{i}: direction-{direction}, expected direction-{expected}")
check(len(page.times) == len(page.items),
      f"{len(page.times)} .time labels for {len(page.items)} items")

ranges = []
for label, line in page.times:
    span = date_range(label)
    if span is None:
        notes.append(f"line {line}: unparsed date {label!r}")
    else:
        ranges.append((span[0], span[1], label, line))
# conservative: a wide range (year/season/month) followed by a narrower entry
# inside it is ambiguous, so only a range entirely before the previous one fails
for prev, cur in zip(ranges, ranges[1:]):
    if cur[1] <= prev[0]:
        errors.append(f"line {cur[3]}: {cur[2]!r} is before {prev[2]!r} (line {prev[3]})")

for data, line in page.texts:
    for token in re.findall(NUM, data):
        if len(digit_scripts(token)) > 1:
            errors.append(f"line {line}: number {token!r} mixes digit scripts")

for css_file in sorted((ROOT / "css").glob("*.css")):
    css = css_file.read_text(encoding="utf-8")
    for ref in re.findall(r"url\(['\"]?([^)'\"]+)['\"]?\)", css):
        if ref.startswith(("http://", "https://", "data:")):
            continue
        check((css_file.parent / ref).resolve().is_file(),
              f"{css_file.name}: missing local file url({ref})")

if errors:
    print("VALIDATION FAILED:")
    for error in errors:
        print(" -", error)
    sys.exit(1)
print(f"OK: {len(page.items)} timeline items, structure, alternation, chronology, "
      "links, refs, digits all good.")
for note in notes:
    print("note:", note)
