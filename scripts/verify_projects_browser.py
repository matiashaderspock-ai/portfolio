"""Interactions on the static project index and the six case-study URLs."""

from playwright.sync_api import expect
import verify_project_actions as actions

PROJECTS = ["grok", "gastalo", "cumpafit", "monitor",
            "trading-bot-scout", "trading-automations"]
TOPICS = {"ops": ["grok", "monitor"], "apps": ["gastalo", "cumpafit"],
          "markets": PROJECTS[-2:], "all": PROJECTS}


def check(page, home, other, mobile):
    def click(selector):
        item = page.locator(selector)
        item.tap() if mobile else item.click()
        page.wait_for_load_state("domcontentloaded")

    def visible(expected):
        cards = page.locator(".card:visible")
        expect(cards).to_have_count(len(expected))
        assert cards.evaluate_all("items => items.map(a => a.id)") == expected
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    projects = home + "projects/"
    page.goto(home)
    expect(page.locator(".hero h1")).to_be_visible()
    click(".hero .browse")
    expect(page).to_have_url(projects)
    page.go_back()
    expect(page).to_have_url(home)
    page.go_forward()
    visible(PROJECTS)
    for mode in ("list", "grid"):
        click(f'[data-mode="{mode}"]')
        expect(page.locator("[data-mode][aria-pressed=true]")).to_have_attribute("data-mode", mode)
        for topic, slugs in TOPICS.items():
            click(f'[data-filter="{topic}"]')
            visible(slugs)
            expect(page.locator("[role=status]")).to_contain_text(str(len(slugs)))
        if mode == "list":
            click("[data-filter=apps]")
            page.reload()
            visible(TOPICS["apps"])
            click("#cumpafit h2 a")
            state = "?topic=apps&view=list"
            expect(page).to_have_url(projects + "cumpafit/" + state)
            expect(page.locator(".language-switch")).to_have_js_property(
                "href", other + "projects/cumpafit/" + state)
            click(".language-switch")
            expect(page).to_have_url(other + "projects/cumpafit/" + state)
            expect(page.locator(".language-switch")).to_have_js_property(
                "href", home + "projects/cumpafit/" + state)
            click(".language-switch")
            expect(page).to_have_url(projects + "cumpafit/" + state)
            click(".crumb a")
            visible(TOPICS["apps"])
            expect(page.locator(".collection.list")).to_be_visible()
            click("[data-filter=all]")
    links = page.locator(".card h2 a")
    links.first.focus()
    for key, index in [("End", 5), ("Home", 0), ("ArrowRight", 1), ("ArrowLeft", 0)]:
        page.keyboard.press(key)
        expect(links.nth(index)).to_be_focused()
    for slug in PROJECTS:
        click(f"#{slug} h2 a")
        expect(page).to_have_url(projects + slug + "/")
        case = page.locator(".case")
        expect(case).to_have_attribute("id", slug)
        expect(case.locator(".notes section")).to_have_count(3)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        if slug in actions.APPS:
            actions.check(slug, case, mobile)
        if slug == "trading-bot-scout":
            expect(case.locator(".splash .actions a")).to_have_attribute("href", "https://tradingbotscout.com")
        if slug in ("trading-automations", "monitor"):
            expect(case.locator(".splash .actions a")).to_have_count(0)
        if slug in (*actions.APPS, "trading-bot-scout"):
            shot = case.locator(".screenshot img")
            shot.scroll_into_view_if_needed()
            shot.evaluate("e => e.decode()")
            assert shot.evaluate("e => Math.abs(e.width/e.height - e.naturalWidth/e.naturalHeight) < .01")
        click(".back .all-projects")
        expect(page).to_have_url(projects)
    click(".listing .back a")
    expect(page).to_have_url(home)
