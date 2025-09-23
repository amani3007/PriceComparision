import streamlit as st
import sqlite3
import hashlib

# -----------------------
# Database Functions
# -----------------------
def make_hashes(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

def check_hashes(password, hashed_text):
    if make_hashes(password) == hashed_text:
        return hashed_text
    return False

def create_usertable():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS userstable(username TEXT, password TEXT)')
    conn.commit()
    conn.close()

def add_userdata(username, password):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute('INSERT INTO userstable(username, password) VALUES (?,?)', (username, password))
    conn.commit()
    conn.close()

def login_user(username, password):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute('SELECT * FROM userstable WHERE username = ? AND password = ?', (username, password))
    data = c.fetchall()
    conn.close()
    return data


# -----------------------
# Streamlit UI
# -----------------------
st.set_page_config(page_title="Low Price Detection", page_icon="💰", layout="centered")

# Sidebar menu
menu = ["🔑 Login", "🆕 SignUp"]
choice = st.sidebar.radio("Navigation", menu)

# Ensure table exists
create_usertable()

# -----------------------
# Login UI
# -----------------------
if choice == "🔑 Login":
    st.markdown("<h2 style='text-align: center; color: #4CAF50;'>🔐 Welcome Back</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;'>Log in to continue to <b>Low Price Detection System</b></p>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        username = st.text_input("👤 Username")
        password = st.text_input("🔒 Password", type="password")

        if st.button("Login ✅"):
            hashed_pswd = make_hashes(password)
            result = login_user(username, hashed_pswd)

            if result:
                st.success(f"Welcome {username}! 🎉")
                st.balloons()
                st.info("👉 Now you can upload a product image for price detection.")
            else:
                st.error("❌ Incorrect Username/Password")

# -----------------------
# Signup UI
# -----------------------
elif choice == "🆕 SignUp":
    st.markdown("<h2 style='text-align: center; color: #2196F3;'>📝 Create a New Account</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;'>Fill the form below to register</p>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        new_user = st.text_input("👤 Choose a Username")
        new_password = st.text_input("🔒 Choose a Password", type="password")

        if st.button("Sign Up 🚀"):
            hashed_new_password = make_hashes(new_password)
            add_userdata(new_user, hashed_new_password)
            st.success("🎊 Account created successfully!")
            st.info("👉 Go to the Login page to sign in.")
