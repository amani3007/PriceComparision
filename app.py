import streamlit as st
from PIL import Image
import pandas as pd
from utils.image_processor import (
    ProductIdentifier,
    validate_uploaded_file,
    save_temp_file,
    cleanup_temp_file,
)
from utils.price_fetcher import fetch_prices

# --------- Streamlit UI ---------
st.set_page_config(
    page_title="AI Price Compare App",
    page_icon="🛍️",
    layout="centered"
)

st.title("🛍️ AI Product Price Comparison")
st.write(
    "Upload a product image or enter its name manually. "
    
)

# Step 1: Product Identification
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
                product_name, _ = identifier.identify_from_image(temp_path)
                if product_name:
                    st.success(f"✅ Identified Product: **{product_name}**")
                    st.session_state["identified_product"] = product_name
                else:
                    st.error("❌ Could not identify product from image.")
            finally:
                cleanup_temp_file(temp_path)

# Manual input option
manual_input = st.text_input("✍️ Or enter product name manually")
if manual_input:
    st.info(f"Using manually entered product: **{manual_input}**")
    st.session_state["identified_product"] = manual_input

# Step 2: Fetch Prices
if "identified_product" in st.session_state:
    product_name = st.session_state["identified_product"]
    if st.button("💰 Fetch Prices"):
        with st.spinner(f"Fetching prices for **{product_name}**..."):
            results = fetch_prices(product_name, headless=True)

        if results:
            # Convert to DataFrame
            df = pd.DataFrame(results)

            # Highlight lowest price
            lowest_price = df["Price"].min()
            df["Note"] = df["Price"].apply(lambda x: "✅ Lowest Price" if x == lowest_price else "")

            # Add clickable links
            df["Link"] = df["URL"].apply(lambda x: f"[Open Link]({x})")

            # Display as table
            st.subheader("📊 Price Comparison Results")
            st.markdown(
                df[["Title", "Price", "Note", "Link"]].to_markdown(index=False),
                unsafe_allow_html=True
            )
        else:
            st.warning("⚠️ No results found.")

# Debug Info
if st.checkbox("Show Debug Info"):
    st.json(dict(st.session_state))
