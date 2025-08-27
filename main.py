import streamlit as st
import os
from PIL import Image
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
import cv2
import numpy as np
import re
import time

# Page Configuration
st.set_page_config(
    page_title="Price Compare App - Free OCR",
    page_icon="🛍️",
    layout="centered"
)

# Configuration
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
ALLOWED_TYPES = ['jpg', 'jpeg', 'png']

# Free Product Identifier (No Google API)
class FreeProductIdentifier:
    def __init__(self):
        # Brand list for recognition
        self.brands = [
            'apple', 'samsung', 'nike', 'adidas', 'sony', 'dell', 'hp', 
            'lenovo', 'canon', 'microsoft', 'google', 'oneplus', 'xiaomi',
            'realme', 'vivo', 'oppo', 'boat', 'jbl', 'bose', 'lg'
        ]
        
        self.categories = [
            'phone', 'laptop', 'book', 'shirt', 'shoes', 'watch', 
            'headphones', 'speaker', 'camera', 'tablet'
        ]
    
    def identify_from_image(self, image_path):
        """Main function to identify product using free OCR"""
        try:
            # Step 1: Preprocess image for better OCR
            processed = self._preprocess_image(image_path)
            inverted = cv2.bitwise_not(processed)
            results = []
            for img in [processed, inverted]:
                text = self._extract_text_tesseract(img)
                if text:
                    results.append(text)
            combined_text = " ".join(results)
            product_name = self._find_product_name(combined_text)
            if product_name:
                return product_name, None
            return None, "Could not identify product from image."
            
        except Exception as e:
            return None, f"Error during identification: {str(e)}"
    
    def _preprocess_image(self, image_path):
        """Enhance image for better OCR results"""
        # Read image
        img = cv2.imread(image_path)
        
        # Resize (standardize inpu size for OCR)
        img = cv2.resize(img, (0,0), fx=1.5, fy=1.5)
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # Adaptive threshold (better for varying lighting)
        thresh = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 31, 2
        )
        # Sharpen text
        kernel = np.array([[0, -1, 0],
                           [-1, 5, -1],
                           [0, -1, 0]])
        sharpened = cv2.filter2D(thresh, -1, kernel)
        return sharpened

    def _extract_text_tesseract(self, processed_image):
        """Extract text using Tesseract OCR"""
        try:
            configs = [
                r'--oem 3 --psm 6',
                r'--oem 3 --psm 7',
                r'--oem 3 --psm 11'

            ]
            text_results = []
            for config in configs:
                text = pytesseract.image_to_string(processed_image, config=config)
                if text.strip():
                    text_results.append(text.strip())
            if not text_results:
                return None
                # Return the longest meaningful text
            return max(text_results, key=len)
        except Exception as e:
            st.error(f"OCR extraction failed: {e}")
            return None
            
    
    def _find_product_name(self, text):
        """Find product name from extracted text"""
        if not text:
            return None
            
        lines = [line.strip() for line in text.split('\n') if line.strip()]

        filtered = []
        for line in lines:
          # Ignore lines with very few letters
            if len(re.findall(r'[a-zA-Z]', line)) < 2:
                continue
            # Ignore lines that are too short or too long
            if len(line) < 3 or len(line) > 40:
                continue
            filtered.append(line)

        lines = filtered
        
        candidates = []
        for line in lines:
            score = self._calculate_line_score(line)
            if any(b in line.lower() for b in self.brands + self.categories):
                score += 0.5
            candidates.append((line, score))
        if not candidates:
            return None
        best_match = max(candidates, key=lambda x: x[1])
        if best_match[1] > 0.2:
            return best_match[0]
        return None
    
    def _calculate_line_score(self, line):
        """Calculate confidence score for a line of text"""
        line_lower = line.lower()
        score = 0.0
        
        # Brand recognition (high weight)
        for brand in self.brands:
            if brand in line_lower:
                score += 0.5
        
        # Category recognition
        for category in self.categories:
            if category in line_lower:
                score += 0.3
        
        # Length preference (moderate length preferred)
        word_count = len(line.split())
        if 2 <= word_count <= 8:
            score += 0.2
        elif word_count > 12:
            score -= 0.1
        
        # Alphanumeric content (avoid pure numbers or symbols)
        if re.search(r'[a-zA-Z]', line):
            score += 0.1
        
        # Avoid lines with too many special characters
        special_char_ratio = len(re.findall(r'[^a-zA-Z0-9\s]', line)) / len(line)
        if special_char_ratio > 0.2:
            score -= 0.5
        
        return score

# Utility Functions
def validate_uploaded_file(uploaded_file):
    """Simple file validation"""
    if not uploaded_file:
        return False, "No file uploaded"
    
    if uploaded_file.size > MAX_FILE_SIZE:
        return False, "File too large (max 5MB)"
    
    file_type = uploaded_file.type.split('/')[-1].lower()
    if file_type not in ALLOWED_TYPES:
        return False, f"Invalid type. Use: {', '.join(ALLOWED_TYPES)}"
    
    return True, "Valid file"

def save_temp_file(uploaded_file):
    """Save uploaded file temporarily"""
    temp_dir = "temp"
    if not os.path.exists(temp_dir):
        os.makedirs(temp_dir)
    
    file_path = os.path.join(temp_dir, f"temp_{int(time.time())}.jpg")
    
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    return file_path

def cleanup_temp_file(file_path):
    """Delete temporary file"""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except:
        pass

# Main Streamlit App
def main():
    st.title("🛍️ Product Identifier")
    st.write("**Milestone 1:** Upload product image to identify it (No Google API required)")
    
    # Initialize product identifier
    identifier = FreeProductIdentifier()
    
    # Instructions
    with st.expander("📋 Instructions"):
        st.write("1. Upload a clear product image (JPG/PNG)")
        st.write("2. Make sure brand name or text is visible")
        st.write("3. Wait for free OCR to process")
        st.write("4. Verify the result")
    
    # OCR Installation Check
    try:
        import pytesseract
        st.success("✅ Free OCR is ready!")
    except ImportError:
        st.error("❌ Please install: pip install pytesseract")
        st.stop()
    
    st.write("---")
    
    # File Upload
    uploaded_file = st.file_uploader(
        "📸 Choose product image",
        type=['jpg', 'jpeg', 'png'],
        help="Upload a clear image of the product"
    )
    
    if uploaded_file:
        # Validate file
        is_valid, message = validate_uploaded_file(uploaded_file)
        
        if not is_valid:
            st.error(f"❌ {message}")
            return
        
        # Display uploaded image
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("📷 Uploaded Image")
            image = Image.open(uploaded_file)
            st.image(image, caption=uploaded_file.name, use_container_width=True)
            
            # Image info
            st.write(f"**Size:** {image.size[0]} x {image.size[1]}")
            st.write(f"**File Size:** {uploaded_file.size/1024:.1f} KB")
        
        with col2:
            st.subheader("🔍 Free OCR Analysis")
            
            # Process with Free OCR
            with st.spinner("🔍 Processing with free OCR..."):
                # Save temporary file
                temp_path = save_temp_file(uploaded_file)
                
                try:
                    # Identify product using free OCR
                    start_time = time.time()
                    product_name, error = identifier.identify_from_image(temp_path)
                    process_time = time.time() - start_time
                    
                    if product_name:
                        st.success("✅ Product Identified!")
                        st.code(product_name)
                        st.write(f"⏱️ Processing time: {process_time:.2f}s")
                        
                        # Store result for next milestone
                        st.session_state['identified_product'] = product_name
                        st.session_state['milestone1_complete'] = True
                        
                        st.info("🚀 Ready for Milestone 2: Price Comparison!")
                        
                    else:
                        st.warning(f"⚠️ OCR could not identify product clearly")
                        st.write(f"**Reason:** {error}")
                        
                        # Manual input fallback
                        st.write("**Manual Input:**")
                        manual_input = st.text_input(
                            "Enter product name manually:",
                            placeholder="e.g., iPhone 14, Samsung Galaxy S23"
                        )
                        
                        if manual_input:
                            st.session_state['identified_product'] = manual_input
                            st.session_state['milestone1_complete'] = True
                            st.success(f"✅ Using: {manual_input}")
                
                finally:
                    # Cleanup
                    cleanup_temp_file(temp_path)
    
    # Testing Section
    st.write("---")
    st.subheader("🧪 Testing with Free OCR")
    
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.write("**Best Results With:**")
        st.write("• 📱 Clear product boxes/packaging")
        st.write("• 🔤 Large, readable text")
        st.write("• ☀️ Good lighting, high contrast")
        st.write("• 📐 Straight, unrotated images")
    
    with col_b:
        st.write("**OCR Limitations:**")
        st.write("• 📝 Less accurate than Google API")
        st.write("• 🎯 Works best with printed text")
        st.write("• 🔍 May struggle with stylized fonts")
        st.write("• 💡 Manual input always available")
    
    # Show session state for debugging
    if st.checkbox("Show Debug Info"):
        st.write("**Session State:**")
        st.json(dict(st.session_state))

# Run the app
if __name__ == "__main__":
    main()