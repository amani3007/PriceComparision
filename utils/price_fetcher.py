import pandas as pd
import re, time
import pytesseract
from PIL import Image
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from urllib.parse import quote_plus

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
                if price and score >= 2:
                    results.append({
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

# ------------------- Combined Fetch & Sort -------------------
def fetch_prices(product, category=None, headless=True, max_display=5):
    driver = get_driver(headless=headless)
    results = fetch_snapdeal(driver, product, category, max_results=20)
    driver.quit()

    # Filter out low-score items (irrelevant or generic)
    results = [r for r in results if r["Score"] >= 2]

    # Sort by score desc, then price asc
    results.sort(key=lambda r: (-r["Score"], r["Price"]))

    # Limit display
    results = results[:max_display]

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
        print("\n=== Snapdeal Price Comparison ===")
        for r in results:
            print(f"{r['Title']} - ₹{r['Price']} ({r['URL']}) {r['Note']}")
    else:
        print("⚠️ No relevant results found.")



