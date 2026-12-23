# Matias Haderspock · Personal website

A bilingual portfolio for [matiashaderspock.com](https://matiashaderspock.com/). The published tree is plain HTML, CSS and JavaScript. Cloudflare Pages serves `public/` directly from `main`. No build step, framework or package install is required to serve it.

## Local preview and checks

From the project root, run `python3 -m http.server 8000 --bind 127.0.0.1 --directory public`. Open [the English homepage](http://127.0.0.1:8000/) or [the Spanish project gallery](http://127.0.0.1:8000/es/projects/). Serve from the domain root because links are root-relative.

Run the same checks as CI with Python 3.13 and Playwright 1.62.0.

```sh
python3 scripts/check.py
python3 -m pip install playwright==1.62.0
python3 -m playwright install chromium
python3 scripts/verify_browser_smoke.py
```

The static check validates HTML, local links and fragments, the language of each page, canonical URLs, reciprocal hreflang, social metadata, sitemap coverage, asset fingerprints and a 12,000-byte site-wide JavaScript budget. It makes no external requests.

The browser suite starts a loopback server with the site's security headers, blocks third-party requests and tests both languages at desktop and phone widths. It exercises the index, six case studies, navigation history, touch and keyboard controls, installation help, native film dialog, Mission Control, print action, themes, old bookmarks and non-scripted routes. The dialog checks use classic scrollbars to catch page movement. Run `python3 scripts/verify_project_asset_upgrade.py` to simulate a visitor returning with pre-Interchange project assets cached. The optional upgrade test requires the prior release commit in local Git history. Either browser command accepts `--browser /path/to/chromium`.

## Content and navigation

| English | Spanish | Contents |
| --- | --- | --- |
| `/` | `/es/` | Operations, experience, background, X and contact |
| `/projects/` | `/es/projects/` | Six projects with grid, list and subject controls |
| `/projects/<slug>/` | `/es/projects/<slug>/` | Problem, implementation, use and public destinations |
| `/resume/` | `/es/resume/` | Full résumé and print layout |
| `/fleet-visualization/` | `/es/fleet-visualization/` | Standalone film and accessible description |
| `/404.html` | `/es/404.html` | Localized error pages |

- Edit both versions of each page. All 22 pages are complete static documents. Navigation, case studies, native disclosure controls, the film page and browser printing work without scripts. The gallery's filter and view are encoded in the URL.
- The case slugs are `grok`, `gastalo`, `cumpafit`, `monitor`, `trading-bot-scout` and `trading-automations`. Keep `#work`, old case anchors and Mission Control bookmarks on the home pages. The bookmark links work directly without JavaScript and redirect when JavaScript is available.
- Keep the public demo parameters for Gástalo and Cumpafit separate from their personal installation URLs. Screenshots use sample data. The fleet film opens on request, with the standalone film page as a fallback. The animated office illustrates the published roles and uses a pausable ticker. Reduced motion disables animation.
- Manrope and DM Sans are self-hosted WOFF2 files. Their licenses are in `public/assets/fonts/`. The Open road mark uses Sapphire (`#1554D1`) on light surfaces and `#76B9FF` on dark surfaces. Keep both browser icons, the Apple touch icon, the ICO file and both share cards in sync.
- The homepage and share cards use [Efrem Efre’s aerial photograph of the Jönköping interchange in Sweden](https://www.pexels.com/photo/aerial-view-of-jonkoping-highway-interchange-33573583/) under the [Pexels license](https://www.pexels.com/license/). The site serves its own optimized copy. The location label describes where Matias is based. The project thumbnails are illustrations.
- The résumé's print button invokes the browser print dialog. Use A4, an unscaled page and no browser headers or footers for the tested layout.
- The header remembers language and theme locally using `mh-language` and `mh-theme` when storage is available. Light is the default. External visits to the English root respect a saved Spanish preference. Explicit paths keep their own language.
- The home pages lazily load the official X widget for `@mhadagent` with `data-dnt="true"`. A profile link remains visible when the widget is unavailable. The inherited Cloudflare policy in `public/_headers` permits the widget and limits fonts and styles to this site. There are no new tracking integrations, forms or credentials.

## Making a change

Edit the readable application and project scripts directly in `public/assets/`. The timeline retains its source in `scripts/x-timeline.source.js`. After changing referenced CSS, scripts, the interchange photo, share cards or icons, run `python3 scripts/version_assets.py` to refresh cache keys before the checks above. Update shared navigation consistently, and include each new indexable page and its translated partner in `public/sitemap.xml`.

The GitHub Actions workflow runs on pull requests and pushes to main with read-only permissions. Cloudflare Pages handles its own preview and production deployments. Verify the actual public URLs and a missing path in each language after a release.
