from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from urllib.parse import quote_plus
import time, re

# --- Utility to clean price ---
def clean_price(text):
    digits = re.sub(r"[^\d]", "", text)
    return int(digits) if digits else None

# --- Driver Factory ---
def get_driver(headless=True):
    options = Options()
    options.add_argument("--disable-blink-features=AutomationControlled")
    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    return driver

# --- Snapdeal fetch ---
def fetch_snapdeal(driver, product, max_results=5):
    results = []
    query = quote_plus(product)
    url = f"https://www.snapdeal.com/search?keyword={query}"

    driver.get(url)
    time.sleep(2)

    try:
        cards = driver.find_elements(By.CSS_SELECTOR, "div.product-tuple-listing")[:max_results]
        for card in cards:
            try:
                title_el = card.find_element(By.CSS_SELECTOR, "p.product-title")
                title = title_el.text.strip()
                url = card.find_element(By.CSS_SELECTOR, "a").get_attribute("href")
                price_text = card.find_element(By.CSS_SELECTOR, "span.product-price").text
                price = clean_price(price_text)
                results.append({"Title": title, "Price": price, "URL": url})
            except:
                continue
    except Exception as e:
        print("Snapdeal fetch error:", e)

    return results

# --- Combined fetch ---
def fetch_prices(product, headless=True):
    driver = get_driver(headless=headless)
    results = []

    snapdeal_results = fetch_snapdeal(driver, product, max_results=5)
    results.extend(snapdeal_results)

    driver.quit()

    # Filter out results with no price
    results = [r for r in results if r.get("Price") is not None]

    # Highlight lowest price
    if results:
        lowest_price = min(r["Price"] for r in results)
        for r in results:
            r["Note"] = "✅ Lowest Price" if r["Price"] == lowest_price else ""

    return results

# --- CLI Test ---
if __name__ == "__main__":
    product = input("Enter product name: ")
    results = fetch_prices(product, headless=False)
    if results:
        print("\n=== Snapdeal Price Comparison ===")
        for r in results:
            print(f"{r['Title']} - ₹{r['Price']} ({r['URL']}) {r['Note']}")
    else:
        print("⚠️ No results found.")
