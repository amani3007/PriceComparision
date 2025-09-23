# import streamlit as st
# import os
# from PIL import Image
# import pytesseract
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
# import time
# import numpy as np
# import cv2
# import re
# from transformers import CLIPProcessor, CLIPModel
# from rapidfuzz import process
# from pytesseract import Output

# # Page Configuration
# st.set_page_config(
#     page_title="Price Compare App - Milestone 1",
#     page_icon="🛍️",
#     layout="centered"
# )

# MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
# ALLOWED_TYPES = ['jpg', 'jpeg', 'png']

# # --------- Product Identifier ---------
# class ProductIdentifier:
#     def __init__(self):
#         # Expandable list of known brands
#         self.brands = [
#             'apple', 'samsung', 'nike', 'adidas', 'sony', 'dell', 'hp',
#             'lenovo', 'canon', 'microsoft', 'google', 'oneplus', 'xiaomi',
#             'oppo', 'vivo', 'asus', 'huawei', 'lg', 'realme', 'redmi'
#         ]

#         self.model_patterns = [
#             r"(galaxy\s?s\d{1,2}\s?(ultra|plus|pro|max)?)",   # Samsung Galaxy S23 Ultra, S24+
#             r"(iphone\s?\d{1,2}\s?(pro|max|plus)?)",          # iPhone 14 Pro Max
#             r"(inspiron\s?\d{3,5})",                          # Dell Inspiron 3520
#             r"(mi\s?\d{1,2}\s?(pro|max)?)",                   # Xiaomi Mi 11 Pro
#             r"(reno\s?\d{1,2}\s?(pro|max)?)",                 # Oppo Reno 10 Pro
#             r"(\d+\s?(gb|tb|inch|\"))"                        # 12GB, 256GB, 15.6-inch
#         ]

#         # Example product database (extend with scraped data later)
#         self.product_db = [
#             "Samsung Galaxy S23 Ultra",
#             "Samsung Galaxy S24",
#             "iPhone 14 Pro Max",
#             "iPhone 15",
#             "Dell Inspiron 3520",
#             "Oppo Reno 10 Pro",
#             "Xiaomi Mi 11 Pro"
#         ]


#         # Load CLIP model instead of ResNet
#         self.clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
#         self.processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

#     def identify_from_image(self, image_path):
#         """Main function to identify product from image"""
#         # Step 1: OCR-based text extraction
#         detected_text = self._extract_text(image_path)
#         if detected_text:
#             product_name = self._find_product_name(detected_text)
#             if product_name:
#                 return product_name, detected_text

#         # Step 2: CLIP fallback
#         predicted_label = self._classify_image_clip(image_path)
#         if predicted_label:
#             return predicted_label, detected_text

#         return None, detected_text
#     def _correct_orientation(self,img):
#         """detect and correct orientation using Tesseract OSD"""
#         try:
#             osd = pytesseract.image_to_osd(img)
#             rotation = int(re.search('Rotate: (\d+)', osd).group(1))
#             if rotation != 0:
#                 img = img.rotate(-rotation, expand=True)
#             return img
#         except Exception:
#             return img

#     def _extract_text(self, image_path):
#         """Extract text using Tesseract OCR with better preprocessing"""
#         try:
#             img = Image.open(image_path).convert('L')  # grayscale
#             img = img.resize((img.width * 2, img.height * 2))  # upscale
#             # correct oreintation before preprocessing
#             img = self._correct_orientation(img)

#             # OpenCV preprocessing: blur + binarization
#             img = np.array(img)
#             img = cv2.GaussianBlur(img, (5, 5), 0)
#             _, img = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)


#             osd = pytesseract.image_to_osd(Image.fromarray(img), output_type= Output.DICT)
#             rotation = osd.get("rotate", 0)
#             if rotation != 0:
#                 img = cv2.rotate(img, {
#                     90: cv2.ROTATE_90_CLOCKWISE,
#                     180: cv2.ROTATE_180,
#                     270: cv2.ROTATE_90_COUNTERCLOCKWISE
#                     }[rotation])

#             text = pytesseract.image_to_string(Image.fromarray(img),config="--psm 6 --oem 3")
#             return text
#         except Exception as e:
#             print("OCR failed:", e)
#             return None

#     def _find_product_name(self, text):
#         """Identify product from OCR text"""
#         lines = [line.strip() for line in text.split('\n') if len(line.strip()) > 3]
#         candidates = []

#         # 1️⃣ Brand-based filtering
#         for line in lines:
#             lower = line.lower()
#             for brand in self.brands:
#                 if brand in lower:
#                     for pat in self.model_patterns:
#                         if re.search(pat, lower):
#                             candidates.append(line)

#         for line in lines:
#             if re.search(r"([A-Za-z]+\s?\d{1,4}(\s?(Pro|Max|Ultra|Plus))?)", line, re.IGNORECASE):
#                 candidates.append(line)
#             if re.search(r'\d+\s?(GB|TB|Inch|")', line, re.IGNORECASE):
#                 candidates.append(line)
#         if candidates:
#             candidate = max(candidates, key=len)
#             # 🔥 Fuzzy match against known product DB
#             best_match = process.extractOne(candidate, self.product_db)
#             if best_match and best_match[1] > 75:  # confidence threshold
#                 return best_match[0]
#             return candidate

#         # Fallback: return any meaningful line
#         meaningful = [line for line in lines if 5 < len(line) < 80]
#         if meaningful:
#             return max(meaningful, key=len)
#         return None

#     def _classify_image_clip(self, image_path):
#         """Use CLIP to identify closest brand/product"""
#         try:
#             img = Image.open(image_path)
#             inputs = self.processor(text=self.brands, images=img, return_tensors="pt", padding=True)
#             outputs = self.clip_model(**inputs)
#             logits_per_image = outputs.logits_per_image
#             probs = logits_per_image.softmax(dim=1)

#             # Pick best matching brand
#             best_idx = probs.argmax().item()
#             best_brand = self.brands[best_idx].capitalize()
#             return best_brand
#         except Exception:
#             return None

# # --------- Utilities ---------
# def validate_uploaded_file(uploaded_file):
#     if not uploaded_file:
#         return False, "No file uploaded"
#     if uploaded_file.size > MAX_FILE_SIZE:
#         return False, "File too large (max 5MB)"
#     file_type = uploaded_file.type.split('/')[-1].lower()
#     if file_type not in ALLOWED_TYPES:
#         return False, f"Invalid type. Use: {', '.join(ALLOWED_TYPES)}"
#     return True, "Valid file"

# def save_temp_file(uploaded_file):
#     temp_dir = "temp"
#     os.makedirs(temp_dir, exist_ok=True)
#     file_path = os.path.join(temp_dir, f"temp_{int(time.time())}.jpg")
#     with open(file_path, "wb") as f:
#         f.write(uploaded_file.getbuffer())
#     return file_path

# def cleanup_temp_file(file_path):
#     try:
#         if os.path.exists(file_path):
#             os.remove(file_path)
#     except:
#         pass

# # --------- Streamlit App ---------
# def main():
#     st.title("🛍️ AI Product Identifier")
#     st.write("Upload product image to identify it")

#     identifier = ProductIdentifier()

#     uploaded_file = st.file_uploader("📸 Choose product image", type=['jpg','jpeg','png'])
#     if uploaded_file:
#         is_valid, message = validate_uploaded_file(uploaded_file)
#         if not is_valid:
#             st.error(f"❌ {message}")
#             return
        
#         image = Image.open(uploaded_file)
#         st.image(image, caption=uploaded_file.name, use_container_width=True)
        
#         temp_path = save_temp_file(uploaded_file)
#         with st.spinner("🔍 Identifying product..."):
#             try:
#                 product_name, detected_text = identifier.identify_from_image(temp_path)
#                 if product_name:
#                     st.success("✅ Product Identified!")
#                     st.code(product_name)
#                     st.session_state['identified_product'] = product_name
#                     if detected_text:
#                         st.text_area("📖 OCR Extracted Text", detected_text, height=120)
#                 else:
#                     st.error("❌ Identification failed: ")
#             finally:
#                 cleanup_temp_file(temp_path)

#     manual_input = st.text_input("✍️ Or enter product name manually")
#     if manual_input:
#         st.info(f"Using manually entered product: **{manual_input}**")
#         st.session_state['identified_product'] = manual_input

#     if st.checkbox("Show Debug Info"):
#         st.json(dict(st.session_state))

# if __name__ == "__main__":
#     main()







# import streamlit as st
# import os
# from PIL import Image
# import pytesseract
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
# import time
# import pandas as pd
# from transformers import CLIPProcessor, CLIPModel
# import torch

# # Page Configuration
# st.set_page_config(
#     page_title="Price Compare App - Milestone 1",
#     page_icon="🛍️",
#     layout="centered"
# )

# MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
# ALLOWED_TYPES = ['jpg', 'jpeg', 'png']

# # --------- Product Identifier ---------
# class ProductIdentifier:
#     def __init__(self, dataset_path="categories.csv"):
#         # Load categories dataset
#         if os.path.exists(dataset_path):
#             self.categories = pd.read_csv(dataset_path)['category'].dropna().unique().tolist()
#         else:
#             st.warning("⚠️ categories.csv not found, using fallback list")
#             self.categories = ["Smartphone", "Laptop", "Shoes", "Camera"]

#         # Load CLIP model
#         self.clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
#         self.processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

#     def identify_product(self, image_path, top_k=3):
#         """
#         Identify product by combining:
#         1. CLIP category prediction (Top-k)
#         2. OCR text extraction
#         Returns: dict with categories, ocr_text, and fused_query
#         """
#         result = {"categories": [], "ocr_text": "", "fused_query": ""}

#         try:
#             img = Image.open(image_path)

#             # --- CLIP Category Prediction ---
#             inputs = self.processor(text=self.categories, images=img, return_tensors="pt", padding=True)
#             outputs = self.clip_model(**inputs)
#             logits_per_image = outputs.logits_per_image
#             probs = logits_per_image.softmax(dim=1).detach().cpu().numpy()[0]

#             top_indices = probs.argsort()[-top_k:][::-1]
#             result["categories"] = [(self.categories[i], round(probs[i] * 100, 2)) for i in top_indices]

#             # --- OCR Text Extraction ---
#             ocr_text = pytesseract.image_to_string(img).strip()
#             if ocr_text:
#                 result["ocr_text"] = ocr_text

#             # --- Fusion ---
#             best_category = result["categories"][0][0] if result["categories"] else ""
#             if ocr_text:
#                 result["fused_query"] = f"{ocr_text} {best_category}".strip()
#             else:
#                 result["fused_query"] = best_category

#         except Exception as e:
#             print("Product identification failed:", e)

#         return result


# # --------- Utilities ---------
# def validate_uploaded_file(uploaded_file):
#     if not uploaded_file:
#         return False, "No file uploaded"
#     if uploaded_file.size > MAX_FILE_SIZE:
#         return False, "File too large (max 5MB)"
#     file_type = uploaded_file.type.split('/')[-1].lower()
#     if file_type not in ALLOWED_TYPES:
#         return False, f"Invalid type. Use: {', '.join(ALLOWED_TYPES)}"
#     return True, "Valid file"

# def save_temp_file(uploaded_file):
#     temp_dir = "temp"
#     os.makedirs(temp_dir, exist_ok=True)
#     file_path = os.path.join(temp_dir, f"temp_{int(time.time())}.jpg")
#     with open(file_path, "wb") as f:
#         f.write(uploaded_file.getbuffer())
#     return file_path

# def cleanup_temp_file(file_path):
#     try:
#         if os.path.exists(file_path):
#             os.remove(file_path)
#     except:
#         pass

# # --------- Streamlit App (for testing only) ---------
# def main():
#     st.title("🛍️ AI Product Identifier")
#     st.write("Upload product image to identify its category + extract brand/model (OCR + CLIP).")

#     identifier = ProductIdentifier()

#     uploaded_file = st.file_uploader("📸 Choose product image", type=['jpg','jpeg','png'])
#     if uploaded_file:
#         is_valid, message = validate_uploaded_file(uploaded_file)
#         if not is_valid:
#             st.error(f"❌ {message}")
#             return
        
#         image = Image.open(uploaded_file)
#         st.image(image, caption=uploaded_file.name, use_container_width=True)
        
#         temp_path = save_temp_file(uploaded_file)
#         with st.spinner("🔍 Identifying product..."):
#             try:
#                 result = identifier.identify_product(temp_path, top_k=3)
#                 if result["categories"]:
#                     st.success("✅ Top Predictions:")
#                     for cat, conf in result["categories"]:
#                         st.write(f"- **{cat}** ({conf}% confidence)")

#                     if result["ocr_text"]:
#                         st.info(f"📝 OCR Extracted: `{result['ocr_text'][:120]}...`")

#                     st.success(f"🔎 Final Query: **{result['fused_query']}**")
#                     st.session_state["identified_product"] = result["fused_query"]
#                 else:
#                     st.error("❌ Could not identify product")
#             finally:
#                 cleanup_temp_file(temp_path)

#     manual_input = st.text_input("✍️ Or enter product manually")
#     if manual_input:
#         st.info(f"Using manually entered: **{manual_input}**")
#         st.session_state["identified_product"] = manual_input

#     if st.checkbox("Show Debug Info"):
#         st.json(dict(st.session_state))

# if __name__ == "__main__":
#     main()



import streamlit as st
import os
from PIL import Image
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
import time
import pandas as pd
from transformers import CLIPProcessor, CLIPModel
import torch
import re

# ------------------- Page Configuration -------------------
st.set_page_config(
    page_title="Price Compare App - Milestone 1",
    page_icon="🛍️",
    layout="centered"
)

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
ALLOWED_TYPES = ['jpg', 'jpeg', 'png']

# ------------------- Product Identifier -------------------
class ProductIdentifier:
    def __init__(self, dataset_path="categories.csv"):
        # Load categories dataset
        self.category_map = {}
        if os.path.exists(dataset_path):
            df = pd.read_csv(dataset_path)
            df.columns = df.columns.str.strip().str.lower()
            for _, row in df.iterrows():
                category = str(row.get("category", "")).strip().lower()
                if not category:
                    continue
                brands = [b.strip().lower() for b in str(row.get("brands","")).split(",") if b.strip()]
                keywords = [k.strip().lower() for k in str(row.get("keywords","")).split(",") if k.strip()]
                blocked = [b.strip().lower() for b in str(row.get("blocked","")).split(",") if b.strip()]
                self.category_map[category] = {"brands": brands, "keywords": keywords, "blocked": blocked}
        else:
            st.warning("⚠️ categories.csv not found, using fallback list")
            self.category_map = {
                "smartphone": {"brands":["apple","samsung"], "keywords":["phone"], "blocked":[]},
                "laptop": {"brands":["dell","hp"], "keywords":["laptop"], "blocked":[]}
            }

        # CLIP Model
        self.clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
        self.processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

    def identify_product(self, image_path, top_k=3):
        """
        Identify product by combining:
        1. CLIP category prediction
        2. OCR text extraction matched against brands/keywords
        Returns: dict with categories, ocr_text, detected_brand, and fused_query
        """
        result = {"categories": [], "ocr_text": "", "detected_brand": "", "fused_query": ""}

        try:
            img = Image.open(image_path)

            # --- CLIP Category Prediction ---
            categories_list = list(self.category_map.keys())
            inputs = self.processor(text=categories_list, images=img, return_tensors="pt", padding=True)
            outputs = self.clip_model(**inputs)
            logits_per_image = outputs.logits_per_image
            probs = logits_per_image.softmax(dim=1).detach().cpu().numpy()[0]
            top_indices = probs.argsort()[-top_k:][::-1]
            result["categories"] = [(categories_list[i].capitalize(), round(probs[i]*100,2)) for i in top_indices]

            # --- OCR Text Extraction ---
            ocr_text = pytesseract.image_to_string(img).lower()
            ocr_text_clean = re.sub(r"[^a-z0-9\s]", " ", ocr_text)
            result["ocr_text"] = ocr_text_clean

            # --- Brand Detection from OCR ---
            detected_brand = ""
            best_category = result["categories"][0][0].lower() if result["categories"] else ""
            if best_category in self.category_map:
                for brand in self.category_map[best_category]["brands"]:
                    if re.search(rf"\b{re.escape(brand)}\b", ocr_text_clean):
                        detected_brand = brand.capitalize()
                        break

            result["detected_brand"] = detected_brand

            # --- Fusion for Final Query ---
            if detected_brand and best_category:
                result["fused_query"] = f"{detected_brand} {best_category.capitalize()}"
            elif detected_brand:
                result["fused_query"] = detected_brand
            elif best_category:
                result["fused_query"] = best_category.capitalize()
            elif ocr_text_clean:
                result["fused_query"] = ocr_text_clean.strip()
            else:
                result["fused_query"] = "product"

        except Exception as e:
            print("Product identification failed:", e)

        return result

# ------------------- Utilities -------------------
def validate_uploaded_file(uploaded_file):
    if not uploaded_file:
        return False, "No file uploaded"
    if uploaded_file.size > MAX_FILE_SIZE:
        return False, "File too large (max 5MB)"
    file_type = uploaded_file.type.split('/')[-1].lower()
    if file_type not in ALLOWED_TYPES:
        return False, f"Invalid type. Use: {', '.join(ALLOWED_TYPES)}"
    return True, "Valid file"

def save_temp_file(uploaded_file):
    temp_dir = "temp"
    os.makedirs(temp_dir, exist_ok=True)
    file_path = os.path.join(temp_dir, f"temp_{int(time.time())}.jpg")
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return file_path

def cleanup_temp_file(file_path):
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except:
        pass

# ------------------- Streamlit App -------------------
def main():
    st.title("🛍️ AI Product Identifier")
    st.write("Upload product image to identify its category and brand (OCR + CLIP + CSV matching).")

    identifier = ProductIdentifier()

    uploaded_file = st.file_uploader("📸 Choose product image", type=['jpg','jpeg','png'])
    if uploaded_file:
        is_valid, message = validate_uploaded_file(uploaded_file)
        if not is_valid:
            st.error(f"❌ {message}")
            return
        
        image = Image.open(uploaded_file)
        st.image(image, caption=uploaded_file.name, use_container_width=True)
        
        temp_path = save_temp_file(uploaded_file)
        with st.spinner("🔍 Identifying product..."):
            try:
                result = identifier.identify_product(temp_path, top_k=3)
                if result["categories"]:
                    st.success("✅ Top Predictions:")
                    for cat, conf in result["categories"]:
                        st.write(f"- **{cat}** ({conf}% confidence)")

                    if result["ocr_text"]:
                        st.info(f"📝 OCR Extracted: `{result['ocr_text'][:120]}...`")
                    if result["detected_brand"]:
                        st.info(f"🏷️ Detected Brand: **{result['detected_brand']}**")

                    st.success(f"🔎 Final Query: **{result['fused_query']}**")
                    st.session_state["identified_product"] = result["fused_query"]
                else:
                    st.error("❌ Could not identify product")
            finally:
                cleanup_temp_file(temp_path)

    manual_input = st.text_input("✍️ Or enter product manually")
    if manual_input:
        st.info(f"Using manually entered: **{manual_input}**")
        st.session_state["identified_product"] = manual_input

    if st.checkbox("Show Debug Info"):
        st.json(dict(st.session_state))

if __name__ == "__main__":
    main()

