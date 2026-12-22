#!/usr/bin/env python3
"""Verify the current portfolio with assets cached by its pre-Interchange release.

Keep browser caching enabled. A local response policy blocks external fetches.
To replay the test, include the baseline commit in the local Git checkout.
"""
import argparse
import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASELINE = "9aa272f61caf7fe081e6027ec9ec0459da32110f"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        path = urlsplit(self.path).path.lstrip("/")
        if not path or path.endswith("/"):
            path += "index.html"
        if not (ROOT / "public" / path).resolve().is_relative_to(ROOT / "public"):
            return self.send_error(404)
        ref = self.server.ref
        self.server.requests.append(self.path)
        try:
            if ref:
                body = subprocess.check_output(["git", "show", f"{ref}:public/{path}"], cwd=ROOT)
            else:
                body = (ROOT / "public" / path).read_bytes()
        except (OSError, subprocess.CalledProcessError):
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(path)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store" if path.endswith(".html") else "public, max-age=31536000")
        self.send_header("Content-Security-Policy", "default-src 'self'")
        self.end_headers()
        self.wfile.write(body)


def references(page):
    return [page.locator('script[src*="/assets/projects.js"]').get_attribute("src"),
            page.locator('link[href*="/assets/projects.css"]').get_attribute("href")]


def upgrade(browser, server, args, lang):
    home = f"http://127.0.0.1:{server.server_port}/" + ("es/" if lang == "es" else "")
    context = browser.new_context(viewport={"width": 390, "height": 900}, has_touch=True, is_mobile=True)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    server.ref, server.requests = args.baseline, []
    page.goto(home + "#work")
    expect(page.locator(".project-browser.is-ready .project-tile")).to_have_count(6)
    old = references(page)
    assert set(old).issubset(server.requests)
    server.ref, server.requests = args.candidate_ref, []
    page.reload()
    expect(page).to_have_url(home + "projects/")
    expect(page.locator(".card:visible")).to_have_count(6)
    expect(page.locator(".toolbar")).to_be_visible()
    new = references(page)
    for previous, current in zip(old, new):
        if current != previous:
            assert current in server.requests, f"Did not request updated asset {current}"
    page.locator("[data-mode=list]").tap()
    page.locator("[data-filter=apps]").tap()
    expect(page.locator(".collection.list .card:visible")).to_have_count(2)
    page.locator("#gastalo h2 a").press("ArrowRight")
    expect(page.locator("#cumpafit h2 a")).to_be_focused()
    page.screenshot(path=args.output / f"upgrade-{lang}.png")
    page.locator("#gastalo h2 a").tap()
    art = page.locator(".splash .art")
    art.scroll_into_view_if_needed()
    box = art.bounding_box()
    x, y = box["x"] + box["width"] * 0.7, box["y"] + box["height"] / 2
    session = context.new_cdp_session(page)
    for dx in (0, 20, 50, 100):
        session.send("Input.dispatchTouchEvent", {
            "type": "touchMove" if dx else "touchStart", "touchPoints": [{"x": x - dx, "y": y}]})
    session.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    expect(page).to_have_url(home + "projects/cumpafit/")
    expect(page.locator(".project-install")).to_be_visible()
    assert not errors, errors
    context.close()
    print(f"PASS {lang}: cached fan → gallery, filters, keyboard and touch swipe")
    return {"lang": lang, "previous": old, "candidate": new, "requests": server.requests}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", default=BASELINE)
    parser.add_argument("--candidate-ref", help="Optional committed candidate. Defaults to the working tree.")
    parser.add_argument("--browser", help="Optional system Chromium executable")
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/project-asset-upgrade")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(executable_path=args.browser)
        try:
            results = [upgrade(browser, server, args, lang) for lang in ("en", "es")]
        finally:
            browser.close()
            server.shutdown()
    (args.output / "upgrade-results.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
