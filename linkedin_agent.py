# ================================================================
#  LinkedIn Agent — Search + Easy Apply
# ================================================================

import time, random
from playwright.sync_api import sync_playwright, TimeoutError as PWT
from credentials import (LINKEDIN_EMAIL, LINKEDIN_PASSWORD,
                         YOUR_NAME, YOUR_PHONE, YOUR_LOCATION,
                         CURRENT_CTC, EXPECTED_CTC,
                         NOTICE_PERIOD, EXPERIENCE_YRS)
from settings  import JOB_TITLES, LOCATIONS, MAX_APPLIES_LINKEDIN, APPLY_MODE
from scorer    import score_job, is_good_match
from tracker   import add_job, mark_applied


def wait(a=1.5, b=3.0):
    time.sleep(random.uniform(a, b))


def login(page):
    print("\n[LinkedIn] Logging in...")
    page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded")
    wait(2, 3)
    page.fill("#username", LINKEDIN_EMAIL)
    wait(0.5, 1)
    page.fill("#password", LINKEDIN_PASSWORD)
    wait(0.5, 1)
    page.click('button[type="submit"]')
    try:
        page.wait_for_url("**/feed**", timeout=20000)
        print("[LinkedIn] Login successful!")
        return True
    except Exception:
        print("[LinkedIn] Could not auto-login.")
        print("  --> Please log in manually in the browser, then press Enter here.")
        input()
        return True


def _get_text(el) -> str:
    """Safely get inner text from an element."""
    try:
        return el.inner_text().strip() if el else ""
    except Exception:
        return ""


def _try_selectors(card, selectors: list):
    """Try multiple selectors, return first match."""
    for sel in selectors:
        try:
            el = card.query_selector(sel)
            if el:
                return el
        except Exception:
            continue
    return None


def search_jobs(page, title: str, location: str) -> list:
    jobs = []
    try:
        from urllib.parse import quote
        q   = quote(title)
        loc = quote(location)

        # Use the logged-in jobs search URL — different from public URL
        url = (f"https://www.linkedin.com/jobs/search/"
               f"?keywords={q}&location={loc}"
               f"&sortBy=DD&f_TPR=r604800&position=1&pageNum=0")

        print(f"  [LinkedIn] Loading: {url}")
        page.goto(url, wait_until="domcontentloaded", timeout=30000)

        # Wait for job list container to appear — try multiple known containers
        container_found = False
        for container_sel in [
            ".jobs-search-results-list",
            ".scaffold-layout__list",
            '[data-view-name="job-search-results"]',
            ".jobs-search__results-list",
        ]:
            try:
                page.wait_for_selector(container_sel, timeout=8000)
                container_found = True
                print(f"  [LinkedIn] Container found: {container_sel}")
                break
            except Exception:
                continue

        if not container_found:
            print("  [LinkedIn] Container not found — waiting extra 5s...")
            wait(4, 6)

        # Scroll to trigger lazy loading
        for _ in range(4):
            page.evaluate("window.scrollBy(0, 600)")
            wait(1.0, 1.8)

        page.evaluate("window.scrollTo(0, 0)")
        wait(1, 2)

        # --- Try every known card selector LinkedIn has used ---
        card_selectors = [
            # 2024-2025 logged-in selectors
            "li.jobs-search-results__list-item",
            ".job-card-container",
            ".jobs-search-results__list li",
            # attribute-based (most reliable across redesigns)
            "li[data-occludable-job-id]",
            "[data-job-id]",
            # older selectors kept as fallback
            ".jobs-search__results-list li",
            "div[data-view-name='job-card']",
        ]

        cards = []
        for sel in card_selectors:
            found = page.query_selector_all(sel)
            if found:
                cards = found
                print(f"  [LinkedIn] Cards found with selector '{sel}': {len(cards)}")
                break

        if not cards:
            # Last resort — dump page info for debugging
            print("  [LinkedIn] WARNING: No cards found with any selector.")
            print(f"  [LinkedIn] Current URL: {page.url}")
            print(f"  [LinkedIn] Page title: {page.title()}")
            # Try to get any li elements inside job results
            cards = page.query_selector_all("ul li")
            print(f"  [LinkedIn] Generic <li> count: {len(cards)}")

        # --- Extract data from each card ---
        for card in cards[:25]:
            try:
                # Title — try every known selector
                t = _try_selectors(card, [
                    ".job-card-list__title",
                    ".job-card-list__title--link",
                    "a.job-card-list__title",
                    ".base-search-card__title",
                    "strong",
                    "a[data-control-name='jobcard_title']",
                    ".artdeco-entity-lockup__title",
                    "span[aria-hidden='true']",
                ])

                # Company
                c = _try_selectors(card, [
                    ".job-card-container__primary-description",
                    ".job-card-list__company-name",
                    ".base-search-card__subtitle",
                    ".artdeco-entity-lockup__subtitle span",
                    "[data-test-job-card-company-name]",
                ])

                # Location
                lo = _try_selectors(card, [
                    ".job-card-container__metadata-item",
                    ".job-search-card__location",
                    ".artdeco-entity-lockup__caption span",
                    "[data-test-job-card-location]",
                ])

                # Link
                lk = _try_selectors(card, [
                    "a.job-card-list__title",
                    "a.job-card-container__link",
                    "a.base-card__full-link",
                    "a[data-control-name='jobcard_title']",
                    "a",
                ])

                title_txt   = _get_text(t)
                company_txt = _get_text(c)
                loc_txt     = _get_text(lo)

                # Get link href
                link_txt = ""
                if lk:
                    href = lk.get_attribute("href") or ""
                    link_txt = href.split("?")[0] if href else ""

                if not title_txt:
                    continue

                score = score_job(title_txt, title_txt + " " + company_txt)
                jobs.append({
                    "platform":   "LinkedIn",
                    "title":      title_txt,
                    "company":    company_txt,
                    "location":   loc_txt,
                    "experience": "",
                    "salary":     "",
                    "score":      score,
                    "link":       link_txt,
                    "status":     "Found",
                })
            except Exception:
                continue

    except Exception as e:
        print(f"  [LinkedIn] Search error: {e}")
    return jobs


def easy_apply(page, job: dict) -> bool:
    if not job.get("link"):
        return False
    try:
        print(f"  --> Applying: {job['title']} @ {job['company']}")
        page.goto(job["link"], wait_until="domcontentloaded")
        wait(2, 3)

        # Click Easy Apply button — try every known selector
        btn = None
        for sel in [
            'button.jobs-apply-button',
            '.jobs-apply-button--top-card',
            'button[data-control-name="jobdetails_topcard_inapply"]',
            'button:has-text("Easy Apply")',
            '.jobs-s-apply button',
            'button.artdeco-button--primary:has-text("Apply")',
        ]:
            try:
                el = page.query_selector(sel)
                if el and el.is_visible():
                    btn = el
                    break
            except Exception:
                continue

        if not btn:
            print("  --> No Easy Apply button found, skipping.")
            return False

        btn.click()
        wait(2, 3)

        # Multi-step form loop
        for _ in range(10):
            wait(1, 2)

            # Fill contact phone
            for sel in ['input[id*="phoneNumber"]', 'input[autocomplete*="tel"]']:
                el = page.query_selector(sel)
                if el and not el.input_value():
                    el.fill(YOUR_PHONE)

            # Fill city
            for sel in ['input[id*="city"]', 'input[placeholder*="City"]']:
                el = page.query_selector(sel)
                if el and not el.input_value():
                    el.fill(YOUR_LOCATION)
                    wait(0.5, 1)
                    # pick first suggestion if any
                    sug = page.query_selector(".basic-typeahead__selectable")
                    if sug:
                        sug.click()

            # Fill years of experience inputs
            for sel in ['input[id*="experience"]', 'input[id*="Experience"]',
                        'input[placeholder*="year"]', 'input[placeholder*="Year"]']:
                el = page.query_selector(sel)
                if el and not el.input_value():
                    el.fill(EXPERIENCE_YRS)

            # Answer Yes/No radio questions → always pick Yes
            for radio in page.query_selector_all('input[type="radio"]'):
                try:
                    label = page.query_selector(f'label[for="{radio.get_attribute("id")}"]')
                    if label and "yes" in label.inner_text().lower():
                        if not radio.is_checked():
                            radio.click()
                            wait(0.3, 0.6)
                except Exception:
                    pass

            # Dropdowns → pick first non-empty option
            for sel_el in page.query_selector_all("select"):
                try:
                    opts = sel_el.query_selector_all("option")
                    if len(opts) > 1:
                        val = opts[1].get_attribute("value")
                        if val:
                            sel_el.select_option(value=val)
                except Exception:
                    pass

            # Check for Submit button
            submit = page.query_selector('button[aria-label="Submit application"]')
            if submit:
                if APPLY_MODE == "full_auto":
                    submit.click()
                    wait(2, 3)
                    print("  --> Applied!")
                    mark_applied(job)
                    return True
                else:
                    print("  --> Press Enter to submit or 's' to skip: ", end="")
                    if input().strip().lower() != "s":
                        submit.click()
                        wait(2, 3)
                        mark_applied(job)
                        return True
                    return False

            # Next / Review buttons
            nxt = (page.query_selector('button[aria-label="Continue to next step"]') or
                   page.query_selector('button:has-text("Next")') or
                   page.query_selector('button:has-text("Review")'))
            if nxt:
                nxt.click()
            else:
                # Dismiss if stuck
                dismiss = page.query_selector('button[aria-label="Dismiss"]')
                if dismiss:
                    dismiss.click()
                break

    except PWT:
        print(f"  --> Timeout on {job['title']}")
    except Exception as e:
        print(f"  --> Error: {e}")
    return False


def run() -> list:
    applied = []
    count   = 0

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=40)
        ctx     = browser.new_context(
            user_agent=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/122.0.0.0 Safari/537.36"),
            viewport={"width": 1366, "height": 768},
        )
        page = ctx.new_page()

        if not login(page):
            browser.close()
            return []

        # Wait for feed to fully load before searching
        wait(3, 5)
        print("[LinkedIn] Starting job searches...")

        all_jobs = []
        for title in JOB_TITLES:
            for loc in LOCATIONS:
                print(f"\n[LinkedIn] Searching: '{title}' in {loc}")
                jobs = search_jobs(page, title, loc)
                print(f"  Found {len(jobs)} listings")
                all_jobs.extend(jobs)
                wait(2, 4)

        # Deduplicate
        seen, unique = set(), []
        for j in all_jobs:
            key = (j["title"].lower(), j["company"].lower())
            if key not in seen:
                seen.add(key)
                unique.append(j)

        # Sort by score
        unique.sort(key=lambda x: x["score"], reverse=True)

        # Log all to tracker
        for j in unique:
            add_job(j)

        print(f"\n[LinkedIn] {len(unique)} unique jobs found. Starting applications...")

        for job in unique:
            if count >= MAX_APPLIES_LINKEDIN:
                print(f"[LinkedIn] Reached limit of {MAX_APPLIES_LINKEDIN} applications.")
                break
            if job["score"] >= 60:
                if easy_apply(page, job):
                    applied.append(job)
                    count += 1
                wait(3, 6)

        browser.close()

    print(f"\n[LinkedIn] Done — applied to {count} jobs.")
    return applied
