"""Browser smoke. Run proposal_approval_test.py with EPID_BROWSER_PORT first."""
import os
import re

from playwright.sync_api import expect, sync_playwright

base = f"http://127.0.0.1:{os.environ['EPID_BROWSER_PORT']}"
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.environ.get("EPID_CHROMIUM"))
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(base + "/#/series/1")
    page.locator("button[data-f=review]").click()
    search = page.get_by_role("searchbox", name="Filter plan rows")
    search.evaluate("el => window.originalPlanSearch = el")
    search.press_sequentially("S01E01")
    assert search.evaluate("el => el === window.originalPlanSearch && el === document.activeElement")
    expect(page.locator(".plan-table tbody tr")).to_have_count(1)
    page.get_by_role("button", name="Clear filter").click()
    expect(search).to_have_value("")
    expect(page.get_by_role("button", name=re.compile("Review rename"))).to_have_count(1)
    original = page.request.get(base + "/api/series/1/plan").json()
    page.get_by_role("button", name="Review rename to S01E02").click()
    expect(page.get_by_role("button", name="Stage decision")).to_be_visible()
    page.get_by_role("button", name="Cancel", exact=True).click()
    assert page.request.get(base + "/api/series/1/plan").json() == original
    page.get_by_role("button", name="Review rename to S01E02").click()
    page.get_by_role("button", name="Stage decision").click()
    expect(page.get_by_role("button", name="Apply 1 change…")).to_be_enabled()

    # Add series dialog: exactly one folder view at a time. The empty search box
    # shows the complete browser inline (no capped quick-list stacked above it),
    # typing swaps the browser for matches, clearing swaps it back.
    page.goto(base + "/#/")
    page.get_by_role("button", name="+ Add series").click()
    assert page.locator("#browse").count() == 0, "duplicate Browse Folders link is back"
    expect(page.locator("#browser #dirs .item[data-p]")).to_have_count(1, timeout=5000)
    expect(page.locator("#results .item[data-i]")).to_have_count(0)
    dialog_search = page.get_by_role("searchbox", name="Search your library, e.g. lighthouse")
    dialog_search.press_sequentially("Example")
    expect(page.locator("#results .item[data-i]")).to_have_count(1)
    expect(page.locator("#browser #dirs .item[data-p]")).to_have_count(0)
    dialog_search.fill("zzz qqq nothing")
    expect(page.get_by_text("clear the search to browse them all")).to_be_visible()
    dialog_search.fill("")
    expect(page.locator("#browser #dirs .item[data-p]")).to_have_count(1)
    assert not errors, errors
    browser.close()
print("PASS (search keeps focus, weak candidates lack approval, cancel is read-only, approval stages, add-series shows one folder view)")
