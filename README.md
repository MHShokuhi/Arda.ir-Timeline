# Arda.ir-Timeline
## visualizing history of Arda.ir website as a timeline

You can see the most important events of Arda.ir website which is a community for J.R.R. Tolkien fans in Iran as a simple static web page

Timeline code is based on Krishna Babu work at http://codepen.io/krishnab/pen/OPwqbW

Back to top button is based on Claudia Romano work at https://github.com/CodyHouse/back-to-top

Using Lalezar font by Borna Izadpanah (https://github.com/BornaIz) https://fonts.google.com/specimen/Lalezar — self-hosted woff2 subsets in `fonts/` (SIL OFL 1.1, see `fonts/OFL.txt`)

## Project structure

- `index.html` — intro and the full timeline; no build step
- `css/` — `reset.css` and `style.css` (including the `@font-face` rules)
- `js/main.js` — back-to-top behavior
- `fonts/`, `img/` — self-hosted assets
- `scripts/validate.py` — static checks, also run by CI
- `css/index.php`, `js/index.php`, `img/index.php` — PHP stubs that output nothing, used as directory-index guards against Apache directory listings

## Adding an event

Events live in `index.html` inside `<ul class="timeline">`, in chronological order (Persian calendar). Copy an existing item, then:

1. Insert it at the right chronological position — not just at the end of the file.
2. Use the opposite `direction-*` class of the item before it (`direction-r` / `direction-l` must strictly alternate).
3. Fill in title (`.flag`), date (`.time`), and description (`.desc`, optional). External links open in a new tab: `target="_blank" rel="noopener"` (add `nofollow` for social links).

Template:

```html
<!-- Item -->
  <li>
    <div class="direction-r">
      <div class="flag-wrapper">
        <span class="hexa"></span>
        <span class="flag">عنوان رویداد</span>
        <span class="time-wrapper"><span class="time">تاریخ رویداد</span></span>
      </div>
      <div class="desc">توضیح رویداد</div>
    </div>
  </li>
```

## Local preview

Open `index.html` in a browser, or serve the folder:

```
python -m http.server 8000
```

then open http://localhost:8000. The page works without JavaScript; `js/main.js` only powers the back-to-top button.

## Checks

Before committing, run the checks (same ones CI runs):

```
python3 scripts/validate.py
```

On Windows use `python scripts/validate.py`.

The validator checks markup nesting, duplicate ids, timeline item structure, strict `direction-r`/`direction-l` alternation, chronological order of `.time` dates, `target="_blank"` rel attributes, local file references, mixed digit scripts inside one number, and `dir="rtl"` on `<html>`.

## Deployment

Static files. The site is served at https://arda.ir/timeline/; deploy only the public files (`index.html`, `css/`, `js/`, `fonts/`, `img/`) to the web root, not `.git/`, `.github/` or `scripts/`.

CSS/JS are cached for 30 days as `immutable`, so bump the `?v=` query in `index.html` on every deploy that changes `css/` or `js/` (currently `?v=20261222`). Otherwise returning visitors keep running old files against the new page.

## License

- Code: MIT, see `LICENSE` (Copyright (c) 2018 Mohammad H.)
- Lalezar font: SIL OFL 1.1, see `fonts/OFL.txt`
- Site content (Persian text and images): © Arda.ir unless stated otherwise
