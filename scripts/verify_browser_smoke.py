#!/usr/bin/env python3
"""Bounded, loopback-only browser smoke checks for the portfolio.

Start an ephemeral preview automatically. Requires Playwright and Chromium;
use --browser /path/to/chromium to reuse a system installation.
"""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

import verify_project_actions as actions
import verify_project_refinements as refinements
import verify_projects_browser as gallery

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionResetError):
            # Navigating away can abort an in-progress image or media transfer.
            return

    def end_headers(self):
        for line in (ROOT / "public/_headers").read_text().splitlines()[1:]:
            name, value = line.strip().split(": ", 1)
            self.send_header(name, value)
        super().end_headers()

    def log_message(self, *args):
        pass


def check_page(browser, base, language, width):
    mobile = width == 390
    home = base + ("/es/" if language == "es" else "/")
    other = base + ("/" if language == "es" else "/es/")
    for scripts in (True, False):
        context = browser.new_context(
            viewport={"width": width, "height": 900}, has_touch=mobile,
            is_mobile=mobile, java_script_enabled=scripts, reduced_motion="no-preference")
        # Keep browser requests on the loopback server.
        context.route("**/*", lambda route: route.continue_()
                      if route.request.url.startswith(base + "/") else route.abort())
        page = context.new_page()
        page.set_default_timeout(5000)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("response", lambda r: errors.append(f"{r.status} {r.url}")
                if r.url.startswith(base + "/") and r.status >= 400 else None)
        try:
            page.goto(home + "#contact")
            profile = 'a[href="https://x.com/mhadagent"]'
            expect(page.locator(profile)).to_have_count(1)
            expect(page.locator("footer " + profile)).to_be_in_viewport()
            expect(page.locator("#latest-x, .twitter-timeline")).to_have_count(0)
            if scripts:
                gallery.check(page, home, other, mobile)
                refinements.check(page, home, width)
                page.goto(home + "#work")
                expect(page).to_have_url(home + "projects/")
                page.locator(".theme-toggle").click()
                page.locator(".mast nav a[href$='resume/']").click()
                expect(page.locator("html")).to_have_attribute("data-theme", "dark")
                expect(page.locator(".resume-entry")).to_have_count(5)
                page.evaluate("window.print = () => window.printCalled = true")
                page.locator(".print-button").click()
                assert page.evaluate("window.printCalled")
            else:
                actions.without_scripts(page, home, mobile)
            assert not errors, errors
        finally:
            context.close()
    print(f"PASS {language} {width}px: cases, keyboard, swipe, install help, film, roles, CV, no JS", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", help="Optional system Chromium executable")
    args = parser.parse_args()
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT / "public")))
    Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                executable_path=args.browser,
                # Playwright normally hides the scrollbar: that masks this bug.
                ignore_default_args=["--hide-scrollbars"],
                args=["--no-sandbox", "--disable-features=OverlayScrollbar"])
            try:
                for language in ("en", "es"):
                    for width in (1180, 390):
                        check_page(browser, base, language, width)
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
