import streamlit as st
import pandas as pd
from PIL import Image
import pytesseract
from utils.theme_manager import theme_selector
current_theme = theme_selector()
from utils.image_processor import (
    ProductIdentifier,
    validate_uploaded_file,
    save_temp_file,
    cleanup_temp_file,
)
from utils.price_fetcher import fetch_prices

# -------------------------------
# AUTH CHECK
# -------------------------------
if "authenticated" not in st.session_state or not st.session_state["authenticated"]:
    st.warning("⚠️ Please login first from the **Login Page**.")
    st.stop()

st.set_page_config(page_title="Price Comparison", page_icon="🛒")
st.title("🛒 IntelliShop - AI Price Comparison")

# Logout button
if st.sidebar.button("🚪 Logout"):
    st.session_state["authenticated"] = False
    st.session_state.pop("username", None)
    st.success("Logged out successfully")
    st.switch_page("app.py")

# -------------------------------
# Helper for better search queries
# -------------------------------
def build_search_query(category, ocr_text):
    banned_words = [
        "bag", "stand", "cover", "case", "cord",
        "adapter", "holder", "mount", "cable", "strap"
    ]
    clean_text = " ".join(
        [w for w in ocr_text.split() if w.lower() not in banned_words]
    )
    query = f"{category} {clean_text}".strip()
    return query

# -------------------------------
# Step 1: Product Identification
# -------------------------------
identifier = ProductIdentifier()
uploaded_file = st.file_uploader("📸 Upload product image", type=["jpg", "jpeg", "png"])
product_name = None

if uploaded_file:
    is_valid, message = validate_uploaded_file(uploaded_file)
    if not is_valid:
        st.error(f"❌ {message}")
    else:
        image = Image.open(uploaded_file)
        st.image(image, caption=uploaded_file.name, width=300)

        temp_path = save_temp_file(uploaded_file)
        with st.spinner("🔍 Identifying product from image..."):
            try:
                result = identifier.identify_product(temp_path, top_k=3)

                if result["categories"]:
                    st.success("✅ Top Predictions:")

                    # Show top-3 categories in a radio selector
                    options = [f"{cat} ({conf}% confidence)" for cat, conf in result["categories"]]
                    selected = st.radio("👉 Select the most relevant product:", options)
                    chosen_category = selected.split(" (")[0]

                    # Show OCR text if available
                    if result["ocr_text"]:
                        st.info(f"📝 OCR Extracted: `{result['ocr_text'][:120]}...`")

                    # Build refined query
                    fused_query = build_search_query(chosen_category, result["ocr_text"])
                    st.success(f"🔎 Final Query: **{fused_query}**")

                    st.session_state["identified_product"] = fused_query
                else:
                    st.error("❌ Could not identify product from image.")
            finally:
                cleanup_temp_file(temp_path)

# Manual input option
manual_input = st.text_input("✍️ Or enter product name manually")
if manual_input:
    st.info(f"Using manually entered product: **{manual_input}**")
    st.session_state["identified_product"] = manual_input

# -------------------------------
# Step 2: Fetch Prices
# -------------------------------
if "identified_product" in st.session_state:
    product_name = st.session_state["identified_product"]
    if st.button("💰 Fetch Prices"):
        with st.spinner(f"Fetching prices for **{product_name}**..."):
            results = fetch_prices(product_name, headless=True)

        if results:
            df = pd.DataFrame(results)
            lowest_price = df["Price"].min()
            df["Note"] = df["Price"].apply(lambda x: "✅ Lowest Price" if x == lowest_price else "")
            df["Link"] = df["URL"].apply(lambda x: f"[Open Link]({x})")

            st.subheader("📊 Price Comparison Results")
            st.markdown(
                df[["Source","Title", "Price", "Note", "Link"]].to_markdown(index=False),
                unsafe_allow_html=True
            )
        else:
            st.warning("⚠️ No results found.")

# Debug Info
if st.checkbox("Show Debug Info"):
    st.json(dict(st.session_state))




# import streamlit as st
# import pandas as pd
# from PIL import Image
# from utils.image_processor import ProductIdentifier, validate_uploaded_file, save_temp_file, cleanup_temp_file
# from utils.price_fetcher import fetch_prices

# # ------------------------------- AUTH CHECK -------------------------------
# if "authenticated" not in st.session_state or not st.session_state["authenticated"]:
#     st.warning("⚠️ Please login first from the **Login Page**.")
#     st.stop()

# st.set_page_config(page_title="Price Comparison", page_icon="🛒")
# st.title("🛒 AI Product Price Comparison")

# # Logout button
# if st.sidebar.button("🚪 Logout"):
#     st.session_state["authenticated"] = False
#     st.session_state.pop("username", None)
#     st.success("Logged out successfully")
#     st.switch_page("app.py")

# # ------------------------------- Helper: Build Search Query -------------------------------
# def build_search_query(category, ocr_text, detected_brand="", blocked_words=[]):
#     words = [w for w in ocr_text.split() if w.lower() not in blocked_words]
#     query_parts = []
#     if detected_brand:
#         query_parts.append(detected_brand)
#     if category:
#         query_parts.append(category.capitalize())
#     if words:
#         query_parts.extend(words)
#     return " ".join(query_parts).strip()

# # ------------------------------- Step 1: Product Identification -------------------------------
# identifier = ProductIdentifier()
# uploaded_file = st.file_uploader("📸 Upload product image", type=["jpg", "jpeg", "png"])
# product_name = None

# if uploaded_file:
#     is_valid, message = validate_uploaded_file(uploaded_file)
#     if not is_valid:
#         st.error(f"❌ {message}")
#     else:
#         image = Image.open(uploaded_file)
#         st.image(image, caption=uploaded_file.name, width=300)

#         temp_path = save_temp_file(uploaded_file)
#         with st.spinner("🔍 Identifying product from image..."):
#             try:
#                 result = identifier.identify_product(temp_path, top_k=3)

#                 if result["categories"]:
#                     st.success("✅ Top Predictions:")
#                     options = [f"{cat} ({conf}% confidence)" for cat, conf in result["categories"]]
#                     selected = st.radio("👉 Select the most relevant product:", options)
#                     chosen_category = selected.split(" (")[0]

#                     if result["ocr_text"]:
#                         st.info(f"📝 OCR Extracted: `{result['ocr_text'][:120]}...`")
#                     if result["detected_brand"]:
#                         st.info(f"🏷️ Detected Brand: **{result['detected_brand']}**")

#                     # Use blocked words from CSV + global
#                     blocked_words = identifier.category_map.get(chosen_category.lower(), {}).get("blocked", [])
#                     blocked_words += ["bag", "stand", "cover", "case", "cord", "adapter", "holder", "mount", "cable", "strap"]

#                     fused_query = build_search_query(
#                         chosen_category,
#                         result["ocr_text"],
#                         detected_brand=result["detected_brand"],
#                         blocked_words=blocked_words
#                     )
#                     st.success(f"🔎 Final Query: **{fused_query}**")
#                     st.session_state["identified_product"] = fused_query
#                 else:
#                     st.error("❌ Could not identify product from image.")
#             finally:
#                 cleanup_temp_file(temp_path)

# # Manual input fallback
# manual_input = st.text_input("✍️ Or enter product name manually")
# if manual_input:
#     st.info(f"Using manually entered product: **{manual_input}**")
#     st.session_state["identified_product"] = manual_input

# # ------------------------------- Step 2: Fetch Prices -------------------------------
# if "identified_product" in st.session_state:
#     product_name = st.session_state["identified_product"]
#     if st.button("💰 Fetch Prices"):
#         with st.spinner(f"Fetching prices for **{product_name}**..."):
#             results = fetch_prices(product_name, headless=True, max_display=10)

#         if results:
#             df = pd.DataFrame(results)
#             lowest_price = df["Price"].min()
#             df["Note"] = df["Price"].apply(lambda x: "✅ Lowest Price" if x == lowest_price else "")
#             df["Link"] = df["URL"].apply(lambda x: f"[Open Link]({x})")

#             st.subheader("📊 Price Comparison Results")
#             st.dataframe(df[["Title", "Price", "Note", "Link"]], use_container_width=True)
#         else:
#             st.warning("⚠️ No relevant results found.")

# # Debug Info
# if st.checkbox("Show Debug Info"):
#     st.json(dict(st.session_state))


