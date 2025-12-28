import time
import random
import os
import pyperclip
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import NoSuchElementException, ElementClickInterceptedException, StaleElementReferenceException

# Settings
base_url = "https://www.glassdoor.ca/Job/united-states-allen-bradley-jobs-SRCH_IL.0,13_IN1_KO14,27.htm"
OUTPUT_DIR = "glassdoor_pages"
MAX_SHOW_MORE_CLICKS = 50

os.makedirs(OUTPUT_DIR, exist_ok=True)

def get_completed_pages():
    completed_pages = []
    if os.path.exists(OUTPUT_DIR):
        for filename in os.listdir(OUTPUT_DIR):
            if filename.startswith("page_") and filename.endswith(".txt") and not filename.endswith("_FAILED.txt"):
                try:
                    page_num = int(filename.replace("page_", "").replace(".txt", ""))
                    file_path = os.path.join(OUTPUT_DIR, filename)
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        if len(content.strip()) > 100:
                            completed_pages.append(page_num)
                except:
                    continue
    return sorted(completed_pages)

def random_delay(min_seconds, max_seconds):
    delay = random.uniform(min_seconds, max_seconds)
    time.sleep(delay)
    return delay

def setup_driver():
    chrome_options = Options()
    chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    driver = webdriver.Chrome(options=chrome_options)
    return driver

def human_like_scroll(driver):
    print("  Scrolling to load content...")
    scroll_steps = [(0, 300), (300, 800), (800, 1500), (1500, "bottom")]
    
    for start, end in scroll_steps:
        if end == "bottom":
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        else:
            driver.execute_script(f"window.scrollTo({start}, {end});")
        random_delay(0.2, 0.8)

def copy_page_content(driver):
    try:
        pyperclip.copy("")
        random_delay(0.3, 0.7)
        
        body = driver.find_element(By.TAG_NAME, "body")
        body.click()
        random_delay(0.5, 1.2)
        
        print("  Selecting all content...")
        actions = ActionChains(driver)
        actions.key_down(Keys.CONTROL)
        random_delay(0.1, 0.3)
        actions.send_keys('a')
        random_delay(0.1, 0.3)
        actions.key_up(Keys.CONTROL)
        actions.perform()
        
        random_delay(0.8, 1.5)
        print("  Copying to clipboard...")
        
        actions = ActionChains(driver)
        actions.key_down(Keys.CONTROL)
        random_delay(0.1, 0.25)
        actions.send_keys('c')
        random_delay(0.1, 0.25)
        actions.key_up(Keys.CONTROL)
        actions.perform()
        
        random_delay(1.2, 2.5)
        content = pyperclip.paste()
        
        if content and len(content.strip()) > 100:
            return content
            
        print("  Method 1 failed, trying alternative...")
        random_delay(1.0, 2.0)
        
        body.click()
        random_delay(0.3, 0.8)
        driver.execute_script("document.execCommand('selectAll', false, null);")
        random_delay(0.5, 1.2)
        driver.execute_script("document.execCommand('copy', false, null);")
        random_delay(1.0, 2.0)
        
        return pyperclip.paste()
        
    except Exception as e:
        print(f"  Error during copy: {e}")
        return ""

def click_show_more_until_complete(driver, max_clicks=MAX_SHOW_MORE_CLICKS):
    print("  Looking for 'Show more jobs' button...")
    
    clicks_count = 0
    same_count_streak = 0
    
    while clicks_count < max_clicks:
        try:
            random_delay(1.5, 3.0)
            
            show_more_button = None
            show_more_selectors = [
                "button[data-test='load-more']",
                "button.LoadMore",
                "button.load-more",
                "button.moreJobs",
                "button.more-jobs"
            ]
            
            for selector in show_more_selectors:
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed() and element.is_enabled():
                            if "more" in element.text.lower() or "load" in element.text.lower():
                                show_more_button = element
                                break
                    if show_more_button:
                        break
                except:
                    continue
            
            if not show_more_button:
                for xpath in ["//button[contains(text(), 'Show more')]", "//button[contains(text(), 'Load more')]"]:
                    try:
                        elements = driver.find_elements(By.XPATH, xpath)
                        for element in elements:
                            if element.is_displayed() and element.is_enabled():
                                show_more_button = element
                                break
                        if show_more_button:
                            break
                    except:
                        continue
            
            if not show_more_button:
                print(f"    No 'Show more' button found after {clicks_count} clicks")
                break
            
            job_selectors = ["[data-test='jobListing']", ".jobListing", ".job-card", "[data-test='job-card']"]
            current_job_count = 0
            for selector in job_selectors:
                try:
                    jobs = driver.find_elements(By.CSS_SELECTOR, selector)
                    current_job_count = len(jobs)
                    if current_job_count > 0:
                        break
                except:
                    continue
            
            print(f"    Found {current_job_count} jobs so far, clicking 'Show more'...")
            
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", show_more_button)
            random_delay(0.5, 1.2)
            
            try:
                show_more_button.click()
            except (ElementClickInterceptedException, StaleElementReferenceException):
                driver.execute_script("arguments[0].click();", show_more_button)
            
            clicks_count += 1
            print(f"    Click #{clicks_count} completed")
            
            random_delay(2.5, 4.5)
            
            new_job_count = 0
            for selector in job_selectors:
                try:
                    jobs = driver.find_elements(By.CSS_SELECTOR, selector)
                    new_job_count = len(jobs)
                    if new_job_count > 0:
                        break
                except:
                    continue
            
            if new_job_count > current_job_count:
                print(f"    ✓ Loaded {new_job_count - current_job_count} new jobs (Total: {new_job_count})")
                same_count_streak = 0
            else:
                same_count_streak += 1
                print(f"    ⚠ No new jobs loaded (still {new_job_count} jobs)")
                
                if same_count_streak >= 2:
                    print(f"    ✓ Reached the end - all {new_job_count} jobs loaded")
                    break
            
            random_delay(1.0, 2.5)
            
        except Exception as e:
            print(f"    Error clicking 'Show more': {e}")
            random_delay(2.0, 3.0)
            continue
    
    print(f"  Finished clicking 'Show more'. Total clicks: {clicks_count}")
    
    driver.execute_script("window.scrollTo(0, 0);")
    random_delay(0.5, 1.0)
    
    total_height = driver.execute_script("return document.body.scrollHeight")
    current_position = 0
    scroll_step = 500
    
    while current_position < total_height:
        driver.execute_script(f"window.scrollTo(0, {current_position});")
        current_position += scroll_step
        random_delay(0.1, 0.3)
    
    driver.execute_script("window.scrollTo(0, 0);")
    random_delay(0.5, 1.0)
    
    return clicks_count

def build_url(page_number):
    if page_number == 1:
        return base_url
    elif "?p=" in base_url:
        return base_url.replace("?p=", f"?p={page_number}")
    elif "&p=" in base_url:
        return f"{base_url}&p={page_number}"
    elif "page=" in base_url:
        return base_url.replace("page=", f"page={page_number}")
    else:
        if "?" in base_url:
            return f"{base_url}&page={page_number}"
        else:
            return f"{base_url}?page={page_number}"

def scrape_single_page(driver, page_number):
    print(f"\n{'='*60}")
    print(f"📄 Processing page {page_number}")
    print(f"{'='*60}")
    
    url = build_url(page_number)
    print(f"🌐 URL: {url}")
    
    pre_nav_delay = random_delay(1.0, 3.0)
    print(f"⏳ Waiting {pre_nav_delay:.1f}s before navigation...")
    
    driver.get(url)
    print("✅ Page loaded, waiting for content...")
    
    initial_load = random_delay(4.0, 8.0)
    print(f"⏳ Initial load complete (waited {initial_load:.1f}s)")
    
    print("\n🔄 Loading all jobs by clicking 'Show more jobs'...")
    total_clicks = click_show_more_until_complete(driver)
    
    print("\n📜 Final human-like scroll...")
    human_like_scroll(driver)
    
    random_delay(1.0, 2.0)
    
    print("\n📋 Copying page content...")
    content = copy_page_content(driver)
    
    if content and len(content.strip()) > 100:
        file_path = os.path.join(OUTPUT_DIR, f"page_{page_number}.txt")
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(f"URL: {url}\n")
            f.write(f"Show More Clicks: {total_clicks}\n")
            f.write(f"Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("-" * 80 + "\n\n")
            f.write(content)
        print(f"✅ Successfully saved page {page_number} ({len(content)} characters)")
        return "SUCCESS", content, total_clicks
    else:
        file_path = os.path.join(OUTPUT_DIR, f"page_{page_number}_FAILED.txt")
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(f"Failed to copy content from {url}\n")
            f.write(f"Show More Clicks attempted: {total_clicks}\n")
        return "FAILED", content, total_clicks

def main():
    pages_to_scrape = get_completed_pages()
    if pages_to_scrape:
        next_page = max(pages_to_scrape) + 1
    else:
        next_page = 1
    
    pages_to_scrape = list(range(next_page, next_page + 3))
    
    print(f"\n📊 Progress Summary:")
    print(f"   Already completed: {get_completed_pages()}")
    print(f"   Next pages to scrape: {pages_to_scrape}")
    
    if not pages_to_scrape:
        print("❌ No pages to scrape.")
        return
    
    print(f"\n🚀 Starting with page {pages_to_scrape[0]}...")
    
    driver = None
    for retry in range(3):
        try:
            driver = setup_driver()
            current_url = driver.current_url
            if base_url not in current_url:
                print(f"   🧭 Navigating to target URL...")
                driver.get(base_url)
                time.sleep(5)
            break
        except Exception as e:
            if retry < 2:
                print(f"   ⚠ Connection attempt {retry+1} failed, retrying...")
                time.sleep(3)
            else:
                print(f"❌ Failed to connect after 3 attempts")
                print("Make sure Chrome is running with:")
                print("--remote-debugging-port=9222 --user-data-dir=/tmp/chrome_debug_profile")
                return
    
    if not driver:
        return
    
    try:
        for page_number in pages_to_scrape:
            status, content, clicks = scrape_single_page(driver, page_number)
            
            if status == "SUCCESS":
                if page_number != pages_to_scrape[-1]:
                    if random.random() < 0.3:
                        delay = random.uniform(20, 40)
                        print(f"\n⏳ Taking a longer break... ({delay:.1f}s)")
                    else:
                        delay = random.uniform(10, 25)
                        print(f"\n⏳ Waiting {delay:.1f} seconds before next page...")
                    time.sleep(delay)
            elif status == "FAILED":
                delay = random.uniform(15, 30)
                print(f"\n⏳ Waiting {delay:.1f}s before trying next page...")
                time.sleep(delay)
                
    except Exception as e:
        print(f"\n❌ Error during scraping: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n✅ Script finished. Browser remains open.")

if __name__ == "__main__":
    main()