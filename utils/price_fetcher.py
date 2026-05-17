# import pandas as pd
# import re, time
# import pytesseract
# from PIL import Image
# from selenium import webdriver
# from selenium.webdriver.chrome.service import Service
# from selenium.webdriver.chrome.options import Options
# from selenium.webdriver.common.by import By
# from webdriver_manager.chrome import ChromeDriverManager
# from urllib.parse import quote_plus

# # ------------------- Global Blocked Words -------------------
# GENERIC_BLOCKED = [
#     "cover", "case", "charger", "cable", "adapter", "earphones",
#     "headset", "bag", "belt", "keychain", "mousepad", "screen protector"
# ]

# # ------------------- Load Category Data -------------------
# def load_category_data(csv_path="categories.csv"):
#     df = pd.read_csv(csv_path)
#     df.columns = df.columns.str.strip().str.lower()

#     category_map = {}
#     for _, row in df.iterrows():
#         category = str(row.get("category", "")).strip().lower()
#         if not category:
#             continue
#         brands = [b.strip().lower() for b in str(row.get("brands", "")).split(",") if b.strip()]
#         keywords = [k.strip().lower() for k in str(row.get("keywords", "")).split(",") if k.strip()]
#         blocked = [b.strip().lower() for b in str(row.get("blocked", "")).split(",") if b.strip()]

#         category_map[category] = {
#             "brands": brands,
#             "keywords": keywords,
#             "blocked": blocked
#         }
#     return category_map

# CATEGORY_DATA = load_category_data("categories.csv")

# # ------------------- OCR & Query Extraction -------------------
# def extract_product_details(image_path, fallback_item="product"):
#     raw_text = pytesseract.image_to_string(Image.open(image_path)).lower()
#     text = re.sub(r"[^a-z0-9\s]", " ", raw_text)

#     detected_brand, detected_category = None, None

#     for category, data in CATEGORY_DATA.items():
#         # Brand detection
#         for brand in data["brands"]:
#             if re.search(rf"\b{re.escape(brand)}\b", text):
#                 detected_brand = brand.capitalize()
#                 detected_category = category
#                 break
#         if detected_category:
#             break

#         # Category/keyword detection
#         for word in [category] + data["keywords"]:
#             if re.search(rf"\b{re.escape(word)}\b", text):
#                 detected_category = category
#                 break

#     # Build query
#     query_parts = []
#     if detected_brand:
#         query_parts.append(detected_brand)
#     if detected_category:
#         query_parts.append(detected_category.capitalize())
#     query = " ".join(query_parts) if query_parts else fallback_item
#     return query, detected_category

# # ------------------- Utility -------------------
# def clean_price(text):
#     digits = re.sub(r"[^\d]", "", text)
#     return int(digits) if digits else None

# def get_driver(headless=True):
#     options = Options()
#     options.add_argument("--disable-blink-features=AutomationControlled")
#     if headless:
#         options.add_argument("--headless=new")
#         options.add_argument("--no-sandbox")
#         options.add_argument("--disable-dev-shm-usage")
#     return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

# # ------------------- Relevance Scoring -------------------
# def relevance_score(title, query, category):
#     title_l = title.lower()
#     score = 0

#     # Query match
#     if re.search(rf"\b{re.escape(query.lower())}\b", title_l):
#         score += 3

#     if category and category in CATEGORY_DATA:
#         # Keywords match
#         for word in [category] + CATEGORY_DATA[category]["keywords"]:
#             if re.search(rf"\b{re.escape(word)}\b", title_l):
#                 score += 2

#         # Brand match
#         for brand in CATEGORY_DATA[category]["brands"]:
#             if re.search(rf"\b{re.escape(brand)}\b", title_l):
#                 score += 2

#         # Category-specific blocked words
#         for word in CATEGORY_DATA[category]["blocked"]:
#             if re.search(rf"\b{re.escape(word)}\b", title_l):
#                 score -= 5

#     # Global generic blocked words
#     for word in GENERIC_BLOCKED:
#         if re.search(rf"\b{re.escape(word)}\b", title_l):
#             score -= 5

#     return score

# # ------------------- Snapdeal Fetch -------------------
# def fetch_snapdeal(driver, product, category=None, max_results=20):
#     results = []
#     query = quote_plus(product)
#     url = f"https://www.snapdeal.com/search?keyword={query}"
#     driver.get(url)
#     time.sleep(2)

#     try:
#         cards = driver.find_elements(By.CSS_SELECTOR, "div.product-tuple-listing")[:max_results]
#         for card in cards:
#             try:
#                 title = card.find_element(By.CSS_SELECTOR, "p.product-title").text.strip()
#                 prod_url = card.find_element(By.CSS_SELECTOR, "a").get_attribute("href")
#                 price_text = card.find_element(By.CSS_SELECTOR, "span.product-price").text
#                 price = clean_price(price_text)

#                 score = relevance_score(title, product, category)
#                 if price and score >= 2:
#                     results.append({
#                         "Title": title,
#                         "Price": price,
#                         "URL": prod_url,
#                         "Score": score
#                     })
#             except:
#                 continue
#     except Exception as e:
#         print("Snapdeal fetch error:", e)

#     return results

# # ------------------- Combined Fetch & Sort -------------------
# def fetch_prices(product, category=None, headless=True, max_display=5):
#     driver = get_driver(headless=headless)
#     results = fetch_snapdeal(driver, product, category, max_results=20)
#     driver.quit()

#     # Filter out low-score items (irrelevant or generic)
#     results = [r for r in results if r["Score"] >= 2]

#     # Sort by score desc, then price asc
#     results.sort(key=lambda r: (-r["Score"], r["Price"]))

#     # Limit display
#     results = results[:max_display]

#     if results:
#         lowest_price = min(r["Price"] for r in results)
#         for r in results:
#             r["Note"] = "✅ Lowest Price" if r["Price"] == lowest_price else ""

#     return results

# # ------------------- CLI Test -------------------
# if __name__ == "__main__":
#     image_path = input("Enter path to product image: ")
#     refined_query, category = extract_product_details(image_path, fallback_item="product")
#     print(f"\n🔎 Detected Query: {refined_query}\n")

#     results = fetch_prices(refined_query, category, headless=False)
#     if results:
#         print("\n=== Snapdeal Price Comparison ===")
#         for r in results:
#             print(f"{r['Title']} - ₹{r['Price']} ({r['URL']}) {r['Note']}")
#     else:
#         print("⚠️ No relevant results found.")


import pandas as pd
import re, time
import pytesseract
import bs4 as BeautifulSoup
from PIL import Image
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from urllib.parse import quote_plus
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time, random, requests

# ------------------- Global Blocked Words -------------------
GENERIC_BLOCKED = [
    "cover", "case", "charger", "cable", "adapter", "earphones",
    "headset", "bag", "belt", "keychain", "mousepad", "screen protector"
]

# ------------------- Load Category Data -------------------
def load_category_data(csv_path="categories.csv"):
    df = pd.read_csv(csv_path)
    df.columns = df.columns.str.strip().str.lower()

    category_map = {}
    for _, row in df.iterrows():
        category = str(row.get("category", "")).strip().lower()
        if not category:
            continue
        brands = [b.strip().lower() for b in str(row.get("brands", "")).split(",") if b.strip()]
        keywords = [k.strip().lower() for k in str(row.get("keywords", "")).split(",") if k.strip()]
        blocked = [b.strip().lower() for b in str(row.get("blocked", "")).split(",") if b.strip()]

        category_map[category] = {
            "brands": brands,
            "keywords": keywords,
            "blocked": blocked
        }
    return category_map

CATEGORY_DATA = load_category_data("categories.csv")

# ------------------- OCR & Query Extraction -------------------
def extract_product_details(image_path, fallback_item="product"):
    raw_text = pytesseract.image_to_string(Image.open(image_path)).lower()
    text = re.sub(r"[^a-z0-9\s]", " ", raw_text)

    detected_brand, detected_category = None, None

    for category, data in CATEGORY_DATA.items():
        # Brand detection
        for brand in data["brands"]:
            if re.search(rf"\b{re.escape(brand)}\b", text):
                detected_brand = brand.capitalize()
                detected_category = category
                break
        if detected_category:
            break

        # Category/keyword detection
        for word in [category] + data["keywords"]:
            if re.search(rf"\b{re.escape(word)}\b", text):
                detected_category = category
                break

    # Build query
    query_parts = []
    if detected_brand:
        query_parts.append(detected_brand)
    if detected_category:
        query_parts.append(detected_category.capitalize())
    query = " ".join(query_parts) if query_parts else fallback_item
    return query, detected_category

# ------------------- Utility -------------------
def clean_price(text):
    digits = re.sub(r"[^\d]", "", text)
    return int(digits) if digits else None

def get_driver(headless=True):
    options = Options()
    options.add_argument("--disable-blink-features=AutomationControlled")
    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

# ------------------- Relevance Scoring -------------------
def relevance_score(title, query, category):
    title_l = title.lower()
    score = 0

    # Query match
    if re.search(rf"\b{re.escape(query.lower())}\b", title_l):
        score += 3

    if category and category in CATEGORY_DATA:
        # Keywords match
        for word in [category] + CATEGORY_DATA[category]["keywords"]:
            if re.search(rf"\b{re.escape(word)}\b", title_l):
                score += 2

        # Brand match
        for brand in CATEGORY_DATA[category]["brands"]:
            if re.search(rf"\b{re.escape(brand)}\b", title_l):
                score += 2

        # Category-specific blocked words
        for word in CATEGORY_DATA[category]["blocked"]:
            if re.search(rf"\b{re.escape(word)}\b", title_l):
                score -= 5

    # Global generic blocked words
    for word in GENERIC_BLOCKED:
        if re.search(rf"\b{re.escape(word)}\b", title_l):
            score -= 5

    return score

# ------------------- Snapdeal Fetch -------------------
def fetch_snapdeal(driver, product, category=None, max_results=20):
    results = []
    query = quote_plus(product)
    url = f"https://www.snapdeal.com/search?keyword={query}"
    driver.get(url)
    time.sleep(2)

    try:
        cards = driver.find_elements(By.CSS_SELECTOR, "div.product-tuple-listing")[:max_results]
        for card in cards:
            try:
                title = card.find_element(By.CSS_SELECTOR, "p.product-title").text.strip()
                prod_url = card.find_element(By.CSS_SELECTOR, "a").get_attribute("href")
                price_text = card.find_element(By.CSS_SELECTOR, "span.product-price").text
                price = clean_price(price_text)

                score = relevance_score(title, product, category)
                if price:
                    results.append({
                         "Source": "Snapdeal",
                        "Title": title,
                        "Price": price,
                        "URL": prod_url,
                        "Score": score
                    })
            except:
                continue
    except Exception as e:
        print("Snapdeal fetch error:", e)

    return results


# ------------------- Shopclues Fetch -------------------
# def fetch_shopclues(driver, product, category=None, max_results=20):
#     results = []
#     query = quote_plus(product)
#     url = f"https://www.shopclues.com/search?q={query}"
#     driver.get(url)
#     time.sleep(2)

#     try:
#         cards = driver.find_elements(By.CSS_SELECTOR, "div.column.col3.search_blocks")[:max_results]
#         for card in cards:
#             try:
#                 title = card.find_element(By.CSS_SELECTOR, "h2").text.strip()
#                 prod_url = card.find_element(By.CSS_SELECTOR, "a").get_attribute("href")
#                 price_text = card.find_element(By.CSS_SELECTOR, "span.p_price").text
#                 price = clean_price(price_text)

#                 score = relevance_score(title, product, category)
#                 if price:
#                     results.append({
#                         "Source": "Shopclues",
#                         "Title": title,
#                         "Price": price,
#                         "URL": prod_url,
#                         "Score": score
#                     })
#             except:
#                 continue
#     except Exception as e:
#         print("Shopclues fetch error:", e)

#     return results
import time
import random
import requests
from urllib.parse import quote_plus
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# -------------------------------
# USER-AGENT POOL
# -------------------------------
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
    "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0",
]

# -------------------------------
# PROXY POOL (OPTIONAL)
# -------------------------------
PROXIES = [
    # e.g., "http://user:pass@proxy:port"
]

def get_random_headers():
    return {"User-Agent": random.choice(USER_AGENTS)}

def scroll_page(driver, scroll_pause=2, max_scrolls=5):
    """Scrolls page gradually to load lazy-loaded products"""
    last_height = driver.execute_script("return document.body.scrollHeight")
    for i in range(max_scrolls):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(scroll_pause + random.uniform(0.5, 1.5))
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height

def fetch_shopclues(driver, product, category=None, max_results=20, retries=5):
    """
    Robust scraper for ShopClues that works at any time.
    Returns a list of dictionaries with Source, Title, Price, URL, Score
    """
    results = []
    query = quote_plus(product)
    url = f"https://www.shopclues.com/search?q={query}"

    for attempt in range(retries):
        try:
            # --------- SELENIUM ATTEMPT ---------
            driver.execute_cdp_cmd("Network.setUserAgentOverride", {"userAgent": random.choice(USER_AGENTS)})
            driver.get(url)
            scroll_page(driver, scroll_pause=2, max_scrolls=5)

            cards = WebDriverWait(driver, 10).until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.column.col3.search_blocks"))
            )

            for card in cards[:max_results]:
                try:
                    title = card.find_element(By.CSS_SELECTOR, "h2").text.strip()
                    prod_url = card.find_element(By.CSS_SELECTOR, "a").get_attribute("href")

                    # multiple price selectors
                    price_text = None
                    for sel in ["span.p_price", "span.p_price_color"]:
                        try:
                            price_text = card.find_element(By.CSS_SELECTOR, sel).text
                            if price_text:
                                break
                        except:
                            continue

                    price = clean_price(price_text) if price_text else None
                    score = relevance_score(title, product, category)

                    if price:
                        results.append({
                            "Source": "Shopclues",
                            "Title": title,
                            "Price": price,
                            "URL": prod_url,
                            "Score": score
                        })
                except:
                    continue

            if results:
                # Remove duplicates
                unique_results = {r["URL"]: r for r in results}.values()
                return list(unique_results)

            # --------- FALLBACK: REQUESTS + BS4 ---------
            headers = get_random_headers()
            proxy = {"http": random.choice(PROXIES), "https": random.choice(PROXIES)} if PROXIES else None
            resp = requests.get(url, headers=headers, proxies=proxy, timeout=10)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "html.parser")
                cards = soup.select("div.column.col3.search_blocks")[:max_results]
                for card in cards:
                    try:
                        title = card.select_one("h2").get_text(strip=True)
                        prod_url = card.select_one("a")["href"]
                        price_tag = card.select_one("span.p_price, span.p_price_color")
                        price_text = price_tag.get_text(strip=True) if price_tag else None
                        price = clean_price(price_text) if price_text else None
                        score = relevance_score(title, product, category)

                        if price:
                            results.append({
                                "Source": "Shopclues",
                                "Title": title,
                                "Price": price,
                                "URL": prod_url,
                                "Score": score
                            })
                    except:
                        continue

            if results:
                # Remove duplicates
                unique_results = {r["URL"]: r for r in results}.values()
                return list(unique_results)

        except Exception as e:
            print(f"[Attempt {attempt+1}] ShopClues error:", e)
            time.sleep(random.uniform(2, 5))  # random delay before retry

    return results


# ------------------- Helper: pick top (one) per source -------------------
def pick_top_per_source(results):
    best = {}
    for r in results:
        src = r.get("Source", "Unknown")
        if src not in best:
            best[src] = r
        else:
            cur = best[src]
            # prefer higher score, if tie prefer lower price
            if (r["Score"] > cur["Score"]) or (r["Score"] == cur["Score"] and r["Price"] < cur["Price"]):
                best[src] = r
    return list(best.values())

# ------------------- Combined Fetch & Sort (returns one result per site) -------------------
def fetch_prices(product, category=None, headless=True, max_display=5):
    driver = get_driver(headless=headless)

    results = []
    results.extend(fetch_snapdeal(driver, product, category, max_results=20))
    results.extend(fetch_shopclues(driver, product, category, max_results=20))


    driver.quit()

    # Filter out low-score items
    results = [r for r in results if r["Score"] >= 2]

    # Keep only one result per source (best by score then price)
    best_by_source = {}
    for r in results:
        src = r["Source"]
        if src not in best_by_source or (r["Score"], -r["Price"]) > (best_by_source[src]["Score"], -best_by_source[src]["Price"]):
            best_by_source[src] = r

    results = list(best_by_source.values())

    # Sort by price
    results.sort(key=lambda r: r["Price"])

    if results:
        lowest_price = min(r["Price"] for r in results)
        for r in results:
            r["Note"] = "✅ Lowest Price" if r["Price"] == lowest_price else ""

    return results


# ------------------- CLI Test -------------------
if __name__ == "__main__":
    image_path = input("Enter path to product image: ")
    refined_query, category = extract_product_details(image_path, fallback_item="product")
    print(f"\n🔎 Detected Query: {refined_query}\n")

    results = fetch_prices(refined_query, category, headless=False)
    if results:
        print("\n=== Price Comparison (one result per website) ===")
        for r in results:
            print(f"[{r['Source']}] {r['Title']} - ₹{r['Price']} ({r['URL']}) {r['Note']}")
    else:
        print("⚠️ No relevant results found.")


