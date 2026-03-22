# ================================================================
#  Naukri Agent — Search + Quick Apply
# ================================================================

import time, random
from playwright.sync_api import sync_playwright, TimeoutError as PWT
from credentials import (NAUKRI_EMAIL, NAUKRI_PASSWORD,
                         YOUR_NAME, YOUR_PHONE, YOUR_LOCATION,
                         CURRENT_CTC, EXPECTED_CTC,
                         NOTICE_PERIOD, EXPERIENCE_YRS)
from settings  import JOB_TITLES, LOCATIONS, MAX_APPLIES_NAUKRI, APPLY_MODE
from scorer    import score_job
from tracker   import add_job, mark_applied


def wait(a=1.5, b=3.0):
    time.sleep(random.uniform(a, b))


def login(page):
    print("\n[Naukri] Logging in...")
    page.goto("https://www.naukri.com/nlogin/login", wait_until="domcontentloaded")
    wait(2, 3)

    try:
        page.fill('input[placeholder="Enter your active Email ID / Username"]',
                  NAUKRI_EMAIL)
        wait(0.5, 1)
        page.fill('input[placeholder="Enter your password"]', NAUKRI_PASSWORD)
        wait(0.5, 1)
        page.click('button[type="submit"]')
        wait(3, 5)
        print("[Naukri] Login submitted.")
    except Exception as e:
        print(f"[Naukri] Login form error: {e}")

    # Handle CAPTCHA / OTP if shown
    if "login" in page.url.lower():
        print("[Naukri] Manual step needed (CAPTCHA/OTP).")
        print("  --> Complete it in the browser, then press Enter here.")
        input()

    print("[Naukri] Logged in!")
    return True


def _txt(el) -> str:
    """Safely extract inner text."""
    try:
        return el.inner_text().strip() if el else ""
    except Exception:
        return ""


def _first(card, selectors: list):
    """Return first element that matches any selector."""
    for sel in selectors:
        try:
            el = card.query_selector(sel)
            if el:
                return el
        except Exception:
            continue
    return None


def _build_url(title: str, location: str) -> str:
    """
    Build the correct Naukri search URL.
    - Slug-based URL works for city names (bengaluru)
    - Query-param URL is used for 'Remote' and fallback
    """
    from urllib.parse import quote
    loc_lower = location.lower().strip()

    if loc_lower in ("remote", "work from home", "wfh"):
        # Remote jobs use query params, not slug
        return (f"https://www.naukri.com/jobs?q={quote(title)}"
                f"&wfhType=remote&jobAge=7&experience=5-12&k={quote(title)}")
    else:
        # City-based slug URL
        slug = title.lower().strip().replace(" ", "-")
        loc  = loc_lower.replace(" ", "-")
        return (f"https://www.naukri.com/{slug}-jobs-in-{loc}"
                f"?jobAge=7&experience=5-12")


def search_jobs(page, title: str, location: str) -> list:
    jobs = []
    try:
        url = _build_url(title, location)
        print(f"  [Naukri] URL: {url}")
        page.goto(url, wait_until="domcontentloaded", timeout=30000)

        # Wait for job cards to render — Naukri uses JS rendering
        # Try each known container selector before giving up
        container_found = False
        for container_sel in [
            ".srp-jobtuple-wrapper",      # current Naukri UI (2024-25)
            ".cust-job-tuple",            # alternate current class
            ".job-tuple-wrapper",         # another variant
            ".jobTupleHeader",            # older UI fallback
            "article.jobTuple",           # old UI fallback
            "[class*='jobTuple']",        # wildcard fallback
            ".list",                      # generic container
        ]:
            try:
                page.wait_for_selector(container_sel, timeout=6000)
                container_found = True
                print(f"  [Naukri] Container found: {container_sel}")
                break
            except Exception:
                continue

        if not container_found:
            print("  [Naukri] No container found yet — waiting 5s extra...")
            wait(4, 6)

        # Scroll to trigger lazy-loaded cards
        for _ in range(4):
            page.evaluate("window.scrollBy(0, 600)")
            wait(0.8, 1.5)
        page.evaluate("window.scrollTo(0, 0)")
        wait(1, 2)

        # Try every known card selector in priority order
        card_selectors_to_try = [
            ".srp-jobtuple-wrapper",       # Naukri 2024-25 primary
            ".cust-job-tuple",             # Naukri 2024-25 alternate
            ".job-tuple-wrapper",          # another 2024 variant
            "article.jobTuple",            # old UI
            ".jobTupleHeader",             # old UI
            "[class*='jobTuple']",         # wildcard
            "[class*='job-tuple']",        # wildcard alternate
        ]

        cards = []
        used_sel = ""
        for sel in card_selectors_to_try:
            found = page.query_selector_all(sel)
            if found:
                cards = found
                used_sel = sel
                break

        print(f"  [Naukri] Cards found: {len(cards)}  (selector: '{used_sel}')")

        if not cards:
            print(f"  [Naukri] DEBUG — page title: {page.title()}")
            print(f"  [Naukri] DEBUG — current URL: {page.url}")
            # Try counting any article or li elements
            arts = page.query_selector_all("article")
            lis  = page.query_selector_all("main li")
            print(f"  [Naukri] DEBUG — <article> count: {len(arts)}, <main li> count: {len(lis)}")

        # Extract data from each card
        for i, card in enumerate(cards[:25]):
            try:
                # Title
                t = _first(card, [
                    "a.title",
                    ".title a",
                    ".jobTitle",
                    "a[class*='title']",
                    "a[title]",
                    ".job-title",
                    "h3 a",
                    "h2 a",
                ])

                # Company
                c = _first(card, [
                    "a.comp-name",
                    ".comp-name",
                    ".companyInfo a",
                    "[class*='comp-name']",
                    "[class*='company']",
                    ".org-name",
                ])

                # Location
                lo = _first(card, [
                    ".locWdth",
                    "li.loc",
                    ".location span",
                    "[class*='location']",
                    ".job-loc",
                    "span[title*='Location']",
                ])

                # Experience
                ex = _first(card, [
                    ".expwdth",
                    "li.exp",
                    ".experience span",
                    "[class*='experience']",
                    "[class*='exp']",
                ])

                # Salary
                sa = _first(card, [
                    ".sal",
                    ".salary span",
                    "[class*='salary']",
                    "[class*='sal']",
                    "li.sal",
                ])

                # Link
                lk = _first(card, [
                    "a.title",
                    ".title a",
                    "a[href*='naukri.com/job-listings']",
                    "a[href*='/job-listings']",
                    "a[href*='-JD-']",
                    "a",
                ])

                title_txt   = _txt(t)
                company_txt = _txt(c)
                loc_txt     = _txt(lo)
                exp_txt     = _txt(ex)
                sal_txt     = _txt(sa)
                link_txt    = lk.get_attribute("href") if lk else ""

                if not title_txt:
                    # Debug: print raw card HTML for first 3 empty ones
                    if i < 3:
                        try:
                            html_snip = card.inner_html()[:300]
                            print(f"  [Naukri] Card {i} empty title. HTML: {html_snip}")
                        except Exception:
                            pass
                    continue

                if link_txt and not link_txt.startswith("http"):
                    link_txt = "https://www.naukri.com" + link_txt

                score = score_job(title_txt, title_txt + " " + company_txt, exp_txt)

                print(f"  [Naukri]   [{score:>3}%] {title_txt[:45]} @ {company_txt[:25]}")

                jobs.append({
                    "platform":   "Naukri",
                    "title":      title_txt,
                    "company":    company_txt,
                    "location":   loc_txt,
                    "experience": exp_txt,
                    "salary":     sal_txt,
                    "score":      score,
                    "link":       link_txt,
                    "status":     "Found",
                })

            except Exception as e:
                print(f"  [Naukri] Card parse error (card {i}): {e}")
                continue

    except Exception as e:
        print(f"  [Naukri] Search error: {e}")

    return jobs


def quick_apply(page, job: dict) -> bool:
    if not job.get("link"):
        return False
    try:
        print(f"  --> Applying: {job['title']} @ {job['company']}")
        page.goto(job["link"], wait_until="domcontentloaded", timeout=30000)
        wait(2, 3)

        # Check if already applied
        for already_sel in [
            'span:has-text("Applied")',
            'button:has-text("Applied")',
            '[class*="applied"]',
        ]:
            if page.query_selector(already_sel):
                print("  --> Already applied, skipping.")
                return False

        # Find Apply button — try every known Naukri selector
        btn = None
        for sel in [
            'button[id="apply-button"]',
            'a[id="apply-button"]',
            'button.apply-button',
            'button[class*="apply"]',
            'a[class*="apply"]',
            'button:has-text("Apply")',
            'button:has-text("Easy Apply")',
            'button:has-text("Apply Now")',
            'div[class*="apply"] button',
        ]:
            try:
                el = page.query_selector(sel)
                if el and el.is_visible():
                    btn = el
                    print(f"  --> Apply button found: {sel}")
                    break
            except Exception:
                continue

        if not btn:
            print(f"  --> No apply button found on: {job['link']}")
            return False

        btn.click()
        wait(2, 3)

        for step in range(8):
            wait(1, 2)

            # Already applied check inside modal
            if page.query_selector(':has-text("already applied")'):
                print("  --> Already applied (modal).")
                return False

            # Current CTC
            for sel in [
                'input[placeholder*="Current CTC"]',
                'input[placeholder*="current CTC"]',
                'input[name*="currentCTC"]',
                'input[id*="currentCTC"]',
                'input[id*="current_ctc"]',
            ]:
                el = page.query_selector(sel)
                if el and not el.input_value():
                    el.fill(CURRENT_CTC)
                    break

            # Expected CTC
            for sel in [
                'input[placeholder*="Expected CTC"]',
                'input[placeholder*="expected CTC"]',
                'input[name*="expectedCTC"]',
                'input[id*="expectedCTC"]',
                'input[id*="expected_ctc"]',
            ]:
                el = page.query_selector(sel)
                if el and not el.input_value():
                    el.fill(EXPECTED_CTC)
                    break

            # Notice period
            for sel in [
                'select[id*="notice"]',
                'select[name*="notice"]',
                'input[placeholder*="Notice"]',
                'input[id*="notice"]',
            ]:
                el = page.query_selector(sel)
                if el:
                    try:
                        tag = el.evaluate("e=>e.tagName.toLowerCase()")
                        if tag == "select":
                            try:
                                el.select_option(label="30 days")
                            except Exception:
                                el.select_option(index=1)
                        elif not el.input_value():
                            el.fill(NOTICE_PERIOD)
                        break
                    except Exception:
                        pass

            # Cover letter
            ta = page.query_selector("textarea")
            if ta and not ta.input_value():
                ta.fill(
                    f"Hi, I am {YOUR_NAME}, a QA professional with {EXPERIENCE_YRS} years of "
                    f"experience in API Testing (Karate, Postman, Bruno), Selenium automation, "
                    f"Oracle SQL, and Banking/Insurance domain. Based in {YOUR_LOCATION}. "
                    f"Excited to contribute to your team!"
                )

            # Dropdowns
            for sel_el in page.query_selector_all("select"):
                try:
                    opts = sel_el.query_selector_all("option")
                    if len(opts) > 1 and not sel_el.input_value():
                        sel_el.select_option(index=1)
                except Exception:
                    pass

            # Submit button
            submit = None
            for sel in [
                'button:has-text("Apply Now")',
                'button:has-text("Submit")',
                'button:has-text("Save & Apply")',
                'button[type="submit"]',
            ]:
                try:
                    el = page.query_selector(sel)
                    if el and el.is_visible():
                        submit = el
                        break
                except Exception:
                    continue

            if submit:
                if APPLY_MODE == "full_auto":
                    submit.click()
                    wait(2, 3)
                    print(f"  --> Applied! (step {step+1})")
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

            # Next / Continue
            nxt = None
            for sel in ['button:has-text("Next")', 'button:has-text("Continue")']:
                try:
                    el = page.query_selector(sel)
                    if el and el.is_visible():
                        nxt = el
                        break
                except Exception:
                    continue

            if nxt:
                nxt.click()
                print(f"  --> Next step ({step+2})...")
            else:
                print(f"  --> No next/submit button at step {step+1}, stopping.")
                break

    except PWT:
        print(f"  --> Timeout on {job['title']}")
    except Exception as e:
        print(f"  --> Error applying: {e}")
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

        # Give Naukri dashboard time to fully settle after login
        wait(3, 5)
        print("[Naukri] Starting job searches...")

        all_jobs = []
        for title in JOB_TITLES:
            for loc in LOCATIONS:
                print(f"\n[Naukri] Searching: '{title}' in {loc}")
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

        unique.sort(key=lambda x: x["score"], reverse=True)

        for j in unique:
            add_job(j)

        print(f"\n[Naukri] {len(unique)} unique jobs found. Starting applications...")

        for job in unique:
            if count >= MAX_APPLIES_NAUKRI:
                print(f"[Naukri] Reached limit of {MAX_APPLIES_NAUKRI} applications.")
                break
            if job["score"] >= 60:
                if quick_apply(page, job):
                    applied.append(job)
                    count += 1
                wait(3, 6)

        browser.close()

    print(f"\n[Naukri] Done — applied to {count} jobs.")
    return applied
