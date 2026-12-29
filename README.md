# Zion Construction LLC website
Static site for GitHub Pages. No install step.

## Editing
Page copy lives in `tools/content/` (services, areas, projects). Layout and the other pages are in `tools/build.py`.
After any change run `python3 tools/build.py`, then commit everything. Do not edit the generated index.html files by hand; the next build overwrites them.

To add trusted vendors, fill in the `VENDORS` list near the top of `tools/build.py`. The page is hidden from search engines until it has at least one.

## Before launch
1. Contact form: put the form service URL in `data-endpoint=""` in `tools/build.py` and rebuild. Until then it prepares a text message to 770-616-2503.
2. Canonicals, sitemap and schema use https://www.zionconstructionga.com/ (the `D` value in build.py).
3. The Elfsight reviews widget is on the home page. Allow the final domain in Elfsight if the widget is domain-restricted.
