import streamlit as st
from utils.theme_manager import theme_selector
current_theme = theme_selector()

st.set_page_config(page_title="About", page_icon="ℹ️", layout="centered")

st.markdown("<h1 style='text-align: center; color: #4B8BBE;'>ℹ️ About Price Comparison App</h1>", unsafe_allow_html=True)
st.markdown("---")

st.markdown("""
Welcome to the **AI-Powered Price Comparison App**! 🛍️

This app helps you **compare product prices across multiple e-commerce platforms** effortlessly.  
You can either **upload a product image** or **enter the product name manually**, and our system will fetch the best available prices for you.

---

### 🔹 Key Features:
- **AI-Based Product Identification:** Upload an image and let the system detect the product brand and category automatically.
- **OCR Text Extraction:** Extracts text from product images for precise search queries.
- **Snapdeal Price Comparison:** Compares prices across listings and highlights the **lowest price**.
- **Blocked Words Filtering:** Eliminates irrelevant accessories like chargers, cases, and cables.
- **Manual Search:** Enter product name manually if image recognition is not suitable.

---

### 📝 How to Use:
1. **Login or Sign Up** from the main page.  
2. Go to **Price Comparison** from the sidebar.  
3. **Upload an image** of the product **OR** type the product name manually.  
4. Click **Fetch Prices** to see a comparison of available prices.  
5. Identify the **lowest price** marked with ✅ and click the link to purchase.

---

### 💡 Tips:
- Ensure the image is **clear and well-lit** for better AI detection.  
- Prefer **close-up shots** of the product to capture brand and model text.  
- Avoid images with multiple products to reduce detection errors.

---

<div style="text-align:center; margin-top:30px;">
  <p style="font-size:16px;">Made with ❤️ using <strong>Python & Streamlit</strong></p>
</div>
""", unsafe_allow_html=True)
