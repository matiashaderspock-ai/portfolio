"""Keep install details and published links usable with and without JavaScript."""
from playwright.sync_api import expect

APPS = {
    "gastalo": "?demo=1&app-version=53",
    "cumpafit": "?demo=1",
}


def check(app, case, mobile):
    app_url = f"https://matiashaderspock-ai.github.io/{app}/"
    demo = case.locator(".splash .actions a")
    expect(demo).to_have_attribute("href", app_url + APPS[app])
    expect(demo).to_have_attribute("target", "_blank")
    assert demo.bounding_box()["height"] >= 44
    detail = case.locator(".project-install")
    summary, personal = detail.locator("summary"), detail.locator("a")
    expect(personal).not_to_be_visible()
    assert summary.bounding_box()["height"] >= 44
    summary.press("Enter")
    expect(personal).to_be_visible()
    expect(personal).to_have_attribute("href", app_url)
    expect(detail.locator("li")).to_have_count(2)
    for text in ("iPhone", "Android", "JSON"):
        expect(detail).to_contain_text(text)
    assert detail.evaluate("e => e.scrollWidth <= e.clientWidth + 1")
    assert personal.bounding_box()["height"] >= 44
    assert personal.bounding_box()["y"] > detail.locator("p").last.bounding_box()["y"]
    summary.press("Space")
    expect(personal).not_to_be_visible()
    if mobile:
        summary.tap()
        expect(personal).to_be_visible()
        summary.tap()
        expect(personal).not_to_be_visible()


def without_scripts(page, home, mobile):
    page.goto(home)
    page.locator(".hero .browse").click()
    expect(page.locator(".toolbar")).not_to_be_visible()
    expect(page.locator(".card:visible")).to_have_count(6)
    for app in APPS:
        page.locator(f"#{app} h2 a").click()
        check(app, page.locator(".case"), mobile)
        page.locator(".crumb a").click()
    page.locator("#grok h2 a").click()
    expect(page.locator(".movie-btn")).not_to_be_visible()
    expect(page.locator("a[href$='fleet-visualization/']")).to_be_visible()
    page.locator(".bot-desk summary").first.click()
    expect(page.locator(".bot-desk[open]")).to_have_count(1)
    page.locator(".mast nav a[href$='resume/']").click()
    expect(page.locator(".resume-sheet")).to_be_visible()
    expect(page.locator(".print-button")).not_to_be_visible()
