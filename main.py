from dotenv import load_dotenv
import os

load_dotenv()
vision_key=os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
print("Vision key:",vision_key)

import streamlit as st
import os
from PIL import Image
from google.cloud import vision
import re
import time

# Page Configuration
st.set_page_config(
    page_title="Price Compare App - Milestone 1",
    page_icon="🛍️",
    layout="centered"
)

# Simple Configuration
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
ALLOWED_TYPES = ['jpg', 'jpeg', 'png']

# Simple Product Identifier
class ProductIdentifier:
    def __init__(self):
        self.vision_client = self._setup_vision_api()
        
        # Simple brand list for recognition
        self.brands = [
            'apple', 'samsung', 'nike', 'adidas', 'sony', 'dell', 'hp', 
            'lenovo', 'canon', 'microsoft', 'google', 'oneplus', 'xiaomi'
        ]
    
    def _setup_vision_api(self):
        """Setup Google Vision API"""
        try:
            if not os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
                st.warning(" Google vision credentials not found. Please set the environment variable.")
                return none
            # Try to initialize Vision client
            return vision.ImageAnnotatorClient()
        except Exception as e:
            st.error(f"Vision API setup failed: {e}")
            return None
    
    def identify_from_image(self, image_path):
        """Main function to identify product from image"""
        if not self.vision_client:
            return None, "Vision API not available"
        
        # Step 1: Extract text from image
        detected_text = self._extract_text(image_path)
        
        # Step 2: Find product name from text
        if detected_text:
            product_name = self._find_product_name(detected_text)
            if product_name:
                return product_name, None
        
        # Step 3: Fallback - use image labels
        labels = self._extract_labels(image_path)
        if labels:
            return labels[0], None
        
        return None, "Could not identify product"
    
    def _extract_text(self, image_path):
        """Extract text from image using Vision API"""
        try:
            with open(image_path, 'rb') as image_file:
                content = image_file.read()
            
            image = vision.Image(content=content)
            response = self.vision_client.text_detection(image=image)
            
            if response.text_annotations:
                return response.text_annotations[0].description
            return None
            
        except Exception:
            return None
    
    def _extract_labels(self, image_path):
        """Extract labels from image as fallback"""
        try:
            with open(image_path, 'rb') as image_file:
                content = image_file.read()
            
            image = vision.Image(content=content)
            response = self.vision_client.label_detection(image=image)
            
            labels = []
            for label in response.label_annotations[:3]:  # Top 3 labels
                if label.score > 0.7:  # High confidence only
                    labels.append(label.description)
            return labels
            
        except Exception:
            return []
    
    def _find_product_name(self, text):
        """Simple logic to find product name in text"""
        lines = text.split('\n')
        
        # Look for lines with brand names
        for line in lines:
            line_clean = line.strip().lower()
            
            # Check if line contains a known brand
            for brand in self.brands:
                if brand in line_clean and len(line.strip()) > 3:
                    # Return the original line (with proper case)
                    return line.strip()
        
        # If no brand found, return the longest meaningful line
        meaningful_lines = [line.strip() for line in lines 
                          if len(line.strip()) > 5 and len(line.strip()) < 50]
        
        if meaningful_lines:
            return max(meaningful_lines, key=len)
        
        return None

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
    if 'identified_product' not in st.session_state:
        st.session_state['identified_product'] = None
    if 'milestone1_complete' not in st.session_state:
        st.session_state['milestone1_complete'] = False
    st.title("🛍️ AI Product Identifier")
    st.write("**Milestone 1:** Upload product image to identify it")
    
    # Initialize product identifier
    identifier = ProductIdentifier()
    
    # Instructions
    with st.expander("📋 Instructions"):
        st.write("1. Upload a clear product image (JPG/PNG)")
        st.write("2. Make sure brand name or text is visible")
        st.write("3. Wait for AI to identify the product")
        st.write("4. Verify the result")
    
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
            st.image(image, caption=uploaded_file.name, use_column_width=True)
            
            # Image info
            st.write(f"**Size:** {image.size[0]} x {image.size[1]}")
            st.write(f"**File Size:** {uploaded_file.size/1024:.1f} KB")
        
        with col2:
            st.subheader("🤖 AI Analysis")
            
            # Process with AI
            with st.spinner("🔍 Analyzing image..."):
                # Save temporary file
                temp_path = save_temp_file(uploaded_file)
                
                try:
                    # Identify product
                    product_name, error = identifier.identify_from_image(temp_path)
                    
                    if product_name:
                        st.success("✅ Product Identified!")
                        st.code(product_name)
                        
                        # Store result for next milestone
                        st.session_state['identified_product'] = product_name
                        st.session_state['milestone1_complete'] = True
                        
                        st.info("🚀 Ready for Milestone 2: Price Comparison!")
                        
                    else:
                        st.error(f"❌ Identification failed: {error}")
                        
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
    st.subheader("🧪 Testing")
    
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.write("**Good Test Images:**")
        st.write("• 📱 Phone boxes with model names")
        st.write("• 📚 Book covers with titles")
        st.write("• 👕 Branded clothing tags")
        st.write("• 💻 Laptop stickers/labels")
    
    with col_b:
        st.write("**Tips for Better Results:**")
        st.write("• ☀️ Good lighting")
        st.write("• 🔤 Clear, readable text")
        st.write("• 📐 Straight angle")
        st.write("• 🎯 Focus on product name/brand")
    
    # Show session state for debugging
    if st.checkbox("Show Debug Info"):
        st.write("**Session State:**")
        st.json(dict(st.session_state))

# Run the app
if __name__ == "__main__":
    main()