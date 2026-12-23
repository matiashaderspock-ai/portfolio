#!/usr/bin/env python3
"""Refresh checked-in cache keys after editing local assets. No deploy step."""
import hashlib
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1] / 'public'
ASSET = re.compile(
    r'(?P<path>/(?:assets/[\w.-]+|media/interchange\.webp|favicon(?:-dark)?\.svg|'
    r'favicon\.ico|apple-touch-icon\.png))\?v=[0-9a-f]{12}'
)


def version(match):
    path = match['path']
    digest = hashlib.sha256((ROOT / path[1:]).read_bytes()).hexdigest()
    return f'{path}?v={digest[:12]}'


if __name__ == '__main__':
    # Refresh the hero and dark logo URLs in CSS before hashing stylesheets.
    for page in [*sorted(ROOT.rglob('*.css')), *sorted(ROOT.rglob('*.html'))]:
        before = page.read_text(encoding='utf-8')
        after = ASSET.sub(version, before)
        if after != before:
            page.write_text(after, encoding='utf-8')
            print(page.relative_to(ROOT))
