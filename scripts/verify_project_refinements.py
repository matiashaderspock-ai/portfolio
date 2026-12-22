"""Swipe, keyboard, focus, modal geometry and Mission Control regressions."""
from playwright.sync_api import expect


def geometry(page):
    return page.evaluate("""() => Object.fromEntries(
      ['body', '.site-header', '.case', '.splash'].map(selector => {
        const box = document.querySelector(selector).getBoundingClientRect();
        return [selector, {left: box.left, width: box.width}];
      }))""")


def assert_stable(before, after):
    for selector in before:
        for dimension in ("left", "width"):
            change = abs(before[selector][dimension] - after[selector][dimension])
            assert change <= 0.5, (
                f"Film shifted {selector} {dimension} by {change:.2f}px: "
                f"{before[selector]} -> {after[selector]}"
            )


def check(page, home, width):
    grok = home + "projects/grok/"
    page.goto(home + "#grok")
    expect(page).to_have_url(grok)
    expect(page.locator(".bot-desk")).to_have_count(13)
    film = page.locator("dialog.project-film")
    video = film.locator("video")
    button = page.locator(".movie-btn")
    expect(video).to_have_attribute("preload", "none")
    assert video.get_attribute("src") is None

    art = page.locator(".splash .art")
    art.scroll_into_view_if_needed()
    box = art.bounding_box()
    x, y = box["x"] + box["width"] * 0.7, box["y"] + box["height"] / 2
    for distance in (22, 100):
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x - distance, y, steps=6)
        page.mouse.up()
        if distance < 48:
            expect(page).to_have_url(grok)
            expect(film).not_to_be_visible()
        else:
            expect(page).to_have_url(home + "projects/gastalo/")
    page.go_back()
    expect(page).to_have_url(grok)
    page.evaluate("document.fonts.ready")
    for dismissal in ("button", "escape", "backdrop"):
        button.focus()
        before = geometry(page)
        if width == 1180:
            assert page.evaluate("innerWidth - document.body.clientWidth") >= 10, (
                "Classic scrollbar fixture is unavailable; shift check is invalid")
        button.press("Enter")
        expect(film).to_be_visible()
        expect(video).to_have_attribute("src", "/media/bot-fleet-night.mp4")
        assert_stable(before, geometry(page))
        scroll_y = page.evaluate("scrollY")
        page.mouse.move(2, 2)
        page.mouse.wheel(0, 300)
        # Browser wheel events are asynchronous.
        page.wait_for_timeout(100)
        assert abs(page.evaluate("scrollY") - scroll_y) <= 0.5
        if dismissal == "button":
            film.locator("button").click()
        elif dismissal == "escape":
            page.keyboard.press("Escape")
        else:
            page.mouse.click(2, 2)
        expect(film).not_to_be_visible()
        expect(button).to_be_focused()
        page.wait_for_function("""() => {
          const video = document.querySelector('.project-film video');
          return !video.hasAttribute('src') && video.paused;
        }""")
        assert_stable(before, geometry(page))

    link = page.locator("a[href$='fleet-visualization/']")
    with page.expect_popup() as popup:
        link.click()
    expect(popup.value).to_have_url(home + "fleet-visualization/")
    expect(popup.value.locator("video source")).to_have_attribute("src", "/media/bot-fleet-night.mp4")
    popup.value.close()
    page.locator('a[href="#mission-control"]').click()
    expect(page.locator("#mission-control")).to_be_in_viewport()
    for desk in page.locator(".bot-desk summary").all()[:2]:
        desk.press("Enter")
        expect(page.locator(".bot-desk[open]")).to_have_count(1)
    page.keyboard.press("Escape")
    expect(page.locator(".bot-desk[open]")).to_have_count(0)
    page.locator(".ticker-toggle").click()
    expect(page.locator(".ticker-toggle")).to_have_attribute("aria-pressed", "true")
