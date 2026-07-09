import asyncio
import json
import urllib.parse
from datetime import datetime
from playwright.async_api import async_playwright

BRAVE_PATH = "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"
OUTPUT_FILE = "scraped_jobs.txt"


async def handle_cloudflare(page):
    """
    Handles Cloudflare full-page challenge.
    The checkbox is rendered DIRECTLY on the main page document (not inside an iframe).
    HTML: <label class="mabZ4"><input type="checkbox">...Verify you are human
    """
    print("[Cloudflare] Checking for challenge (up to 20 seconds)...")

    for attempt in range(20):
        await page.wait_for_timeout(1000)

        try:
            # Step 1: Check if the checkbox is directly on the main page
            # This is the case for Cloudflare full-page challenges
            checkbox = await page.query_selector("input[type='checkbox']")
            if checkbox:
                is_visible = await checkbox.is_visible()
                if is_visible:
                    print(f"[Cloudflare] ✅ Checkbox found on main page (attempt {attempt+1}). Clicking...")
                    await checkbox.click()
                    print("[Cloudflare] ✅ Clicked! Waiting for page to redirect to Upwork...")
                    # Wait until we're back on Upwork (challenge gone)
                    for i in range(30):
                        await page.wait_for_timeout(1000)
                        current_url = page.url
                        if "upwork.com" in current_url and "challenges.cloudflare.com" not in current_url:
                            # Check that the body no longer has the Cloudflare checkbox
                            still_challenged = await page.query_selector("input[type='checkbox']")
                            if not still_challenged:
                                print(f"[Cloudflare] ✅ Challenge resolved after {i+1}s! Now on: {current_url[:60]}")
                                await page.wait_for_timeout(2000)
                                return
                    print("[Cloudflare] ⚠️ Redirected but challenge may persist. Continuing...")
                    return

            # Step 2: Detect challenge via page text  
            body_text = await page.evaluate("document.body ? document.body.innerText : ''")
            if "verify you are human" in body_text.lower():
                print(f"[Cloudflare] ✅ Challenge text detected (attempt {attempt+1}). Trying JS click...")
                await page.evaluate("""
                    const cb = document.querySelector("input[type='checkbox']");
                    if (cb) cb.click();
                    else {
                        const label = document.querySelector(".mabZ4, label");
                        if (label) label.click();
                    }
                """)
                await page.wait_for_timeout(5000)
                return

        except Exception as e:
            print(f"[Cloudflare] Attempt {attempt+1} error: {e}")
            continue

    print("[Cloudflare] No challenge found after 20s. Proceeding...")


async def scrape_keyword(keyword: str, playwright) -> list[dict]:
    """
    Uses Playwright directly (no AI model) to:
    1. Navigate to Upwork search for the keyword.
    2. Wait for real job cards to load.
    3. Click the first job card to open the side drawer.
    4. Extract all fields from the drawer.
    5. Return the extracted data as a list of dicts.
    """
    encoded_keyword = urllib.parse.quote(keyword)
    url = (
        f"https://www.upwork.com/nx/search/jobs/"
        f"?client_hires=1-9,10-&per_page=50&q={encoded_keyword}&sort=recency&t=0,1"
    )
    print(f"\n[Scraper] Keyword: '{keyword}'")
    print(f"[Scraper] URL: {url}")

    browser = await playwright.chromium.launch(
        executable_path=BRAVE_PATH,
        headless=False,
        args=["--no-sandbox", "--disable-blink-features=AutomationControlled"]
    )
    context = await browser.new_context(
        user_agent=(
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    )
    page = await context.new_page()

    jobs_data = []
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        print("[Scraper] Page loaded. Checking for Cloudflare verification...")

        # --- Handle Cloudflare "Verify you are human" checkbox ---
        await handle_cloudflare(page)

        print("[Scraper] Waiting 5s for JS rendering...")
        await page.wait_for_timeout(5000)

        # Wait for real job cards - try multiple selectors in case Upwork's DOM changes
        print("[Scraper] Waiting for real job cards...")
        job_card_selectors = [
            "article.job-tile",
            "[data-test='job-tile']",
            "section.up-card-section",
            ".job-tile",
            "li.job-tile-list-item",
        ]
        found_selector = None
        for sel in job_card_selectors:
            try:
                await page.wait_for_selector(sel, timeout=8000)
                found_selector = sel
                print(f"[Scraper] Found job cards with selector: {sel}")
                break
            except Exception:
                continue

        if not found_selector:
            # Fallback: grab all page text and save it for analysis
            print("[Scraper] ⚠️ Could not find job cards with known selectors. Saving full page text...")
            raw = await page.inner_text("body")
            jobs_data.append({"keyword": keyword, "raw_text": raw})
            return jobs_data

        job_cards = await page.query_selector_all(found_selector)
        print(f"[Scraper] Found {len(job_cards)} job cards. Processing first job...")

        if not job_cards:
            print("[Scraper] No job cards found. Page may have changed structure.")
            return jobs_data

        # Click the first job card's title link
        first_card = job_cards[0]
        title_link = await first_card.query_selector("h2.job-tile-title a, a.job-title-link, h2 a")
        if title_link:
            print("[Scraper] Clicking first job title to open side drawer...")
            await title_link.click()
        else:
            print("[Scraper] Could not find title link. Clicking the card itself...")
            await first_card.click()

        # Wait for the side drawer to open
        print("[Scraper] Waiting for side drawer to load (5s)...")
        await page.wait_for_timeout(5000)

        # Try to find the drawer/detail panel
        drawer_selectors = [
            "[data-test='job-details-flyout']",
            "[class*='job-details']",
            "[class*='drawer']",
            "[class*='sidebar']",
            ".up-card-section",
        ]
        drawer = None
        for sel in drawer_selectors:
            drawer = await page.query_selector(sel)
            if drawer:
                print(f"[Scraper] Found drawer with selector: {sel}")
                break

        if drawer:
            drawer_text = await drawer.inner_text()
        else:
            # Fallback: grab all visible text on page (drawer might not have a unique container)
            print("[Scraper] No specific drawer found. Falling back to full page text...")
            drawer_text = await page.inner_text("body")

        print(f"\n[Scraper] ✅ Extracted text ({len(drawer_text)} chars):\n")
        print(drawer_text[:2000])  # Print first 2000 chars to terminal

        jobs_data.append({
            "keyword": keyword,
            "raw_text": drawer_text,
        })

    except Exception as e:
        print(f"[Scraper] ❌ Error: {e}")
    finally:
        await browser.close()

    return jobs_data


def save_to_file(all_jobs: list[dict]):
    """Saves all extracted job data to the output text file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
        f.write(f"\n{'='*60}\n")
        f.write(f"Upwork Scraper Run: {timestamp}\n")
        f.write(f"{'='*60}\n")
        for job in all_jobs:
            f.write(f"\n[Keyword: {job['keyword']}]\n")
            f.write(job.get("raw_text", "No data extracted."))
            f.write("\n")
    print(f"\n[Scraper] ✅ Data saved to '{OUTPUT_FILE}'")


async def main():
    keywords = ["react native", "python developer", "node.js"]

    all_jobs = []
    async with async_playwright() as playwright:
        for kw in keywords:
            try:
                jobs = await scrape_keyword(kw, playwright)
                all_jobs.extend(jobs)
                # Delay between searches to avoid rate-limiting
                await asyncio.sleep(5)
            except Exception as e:
                print(f"[Main] Error processing keyword '{kw}': {e}")

    save_to_file(all_jobs)


if __name__ == "__main__":
    asyncio.run(main())
