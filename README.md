# Xiaomi Studio

A clean, bilingual (English/Arabic) hub for the Xiaomi Studio community: themes, updates, wallpapers and channel links in one fast page.

**Live site:** https://abanoubwalid6-create.github.io/Themes/

## What's inside

- Single `index.html` file - no build step, no dependencies, loads instantly
- Dark and light themes, remembered between visits
- Full English/Arabic switch with proper RTL layout, also remembered
- Direct cards for every community channel
- Small FAQ section
- Mobile-first responsive design with reduced-motion support

## Channels

| Channel | Link |
| --- | --- |
| Telegram (main updates) | https://t.me/redmi3321 |
| Telegram (community chat) | https://t.me/themes345 |
| Telegram (wallpapers) | https://t.me/themesXiaomia |
| WhatsApp channel | https://whatsapp.com/channel/0029VbC2xVaD8SE4mfwh1H2H |
| YouTube | https://youtube.com/@xiaomi.studio |

## Languages

- English: `/` and `/apps.html`
- Arabic: `/ar/` and `/ar/apps.html`

The Arabic pages are generated from the English ones. Every visible string on both
pages lives in that page's translation dictionary and is marked with `data-i18n`,
so the Arabic version is built by swapping those strings and fixing the relative
paths for the `/ar/` folder. After any edit to `index.html` or `apps.html`, run:

```bash
python tools/build-ar.py
```

Both language versions point at each other with `hreflang` tags, and `sitemap.xml`
lists all four URLs with the same pairs.

## SEO

- Unique title and meta description per page, one `<h1>` per page
- Self-referencing canonical on every page, plus `hreflang` for `en`, `ar` and `x-default`
- `robots.txt` points at `sitemap.xml`, which lists every page with its `lastmod`
- Structured data: `WebSite` + `Organization` and the FAQ on the home page, `CollectionPage` +
  `BreadcrumbList` + an `ItemList` of the apps on the apps page
- App cards are written into the HTML, so the library is readable without JavaScript
- A GitHub Action checks internal links, missing files and the page basics on every push

## Run it

Open `index.html` in any browser, or serve the folder with any static file server. The page is plain HTML, CSS and JavaScript, so it works anywhere, including GitHub Pages.

## Note

Xiaomi Studio is an independent fan community and is not affiliated with Xiaomi.
