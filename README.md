# Arda.ir-Timeline
## visualizing history of Arda.ir website as a timeline

You can see the most important events of Arda.ir website which is a community for J.R.R. Tolkien fans in Iran as a simple static web page

Timeline code is based on Krishna Babu work at http://codepen.io/krishnab/pen/OPwqbW

Back to top button is based on Claudia Romano work at https://github.com/CodyHouse/back-to-top

Using Lalezar font by Borna Izadpanah (https://github.com/BornaIz) https://fonts.google.com/specimen/Lalezar — self-hosted woff2 subsets in `fonts/`

## Adding an event

Events live in `index.html` inside `<ul class="timeline">`, in chronological order (Persian calendar). Copy an existing item, then:

1. Insert it at the right chronological position — not just at the end of the file.
2. Use the opposite `direction-*` class of the item before it (`direction-r` / `direction-l` must strictly alternate).
3. Fill in title (`.flag`), date (`.time`), and description (`.desc`, optional). External links open in a new tab: `target="_blank" rel="noopener"`.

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

Before committing, run the checks (same ones CI runs):

```
python3 scripts/validate.py
```

Open `index.html` in a browser to preview.
