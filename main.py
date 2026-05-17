# import streamlit as st
# import sqlite3
# import hashlib

# # -------------------------------
# # DB SETUP
# # -------------------------------
# conn = sqlite3.connect("users.db")
# c = conn.cursor()
# c.execute("""CREATE TABLE IF NOT EXISTS users (
#                 username TEXT PRIMARY KEY,
#                 password TEXT
#             )""")
# conn.commit()

# def hash_password(password):
#     return hashlib.sha256(password.encode()).hexdigest()

# def add_user(username, password):
#     try:
#         c.execute("INSERT INTO users (username, password) VALUES (?, ?)", 
#                   (username, hash_password(password)))
#         conn.commit()
#         return True
#     except sqlite3.IntegrityError:
#         return False

# def authenticate(username, password):
#     c.execute("SELECT password FROM users WHERE username=?", (username,))
#     record = c.fetchone()
#     if record and record[0] == hash_password(password):
#         return True
#     return False

# # -------------------------------
# # APP CONFIG
# # -------------------------------
# st.set_page_config(page_title="Login / Sign Up", page_icon="🔑")
# st.title("🔑 Welcome to Price Comparison App")

# # -------------------------------
# # AUTH FLOW
# # -------------------------------
# menu = st.radio("Select an option:", ["Login", "Sign Up"], horizontal=True)

# # ---- LOGIN ----
# if menu == "Login":
#     username = st.text_input("Username")
#     password = st.text_input("Password", type="password")

#     if st.button("Login"):
#         if authenticate(username, password):
#             st.session_state["authenticated"] = True
#             st.session_state["username"] = username
#             st.success("✅ Login successful! Redirecting...")
#             st.switch_page("pages/2_PriceApp.py")
#         else:
#             st.error("❌ Invalid username or password")

# # ---- SIGN UP ----
# elif menu == "Sign Up":
#     new_user = st.text_input("Choose a username")
#     new_pass = st.text_input("Choose a password", type="password")
#     confirm_pass = st.text_input("Confirm password", type="password")

#     if st.button("Create Account"):
#         if new_pass != confirm_pass:
#             st.error("⚠️ Passwords do not match! Please re-enter.")
#         elif add_user(new_user, new_pass):
#             st.success("🎉 Account created successfully! Please login now.")
#         else:
#             st.error("⚠️ Username already exists, choose another.")



import streamlit as st
import sqlite3
import hashlib

# -------------------------------
# DB SETUP
# -------------------------------
conn = sqlite3.connect("users.db")
c = conn.cursor()
c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        password TEXT
    )
""")
conn.commit()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def add_user(username, password):
    try:
        c.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)", 
            (username, hash_password(password))
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False

def authenticate(username, password):
    c.execute("SELECT password FROM users WHERE username=?", (username,))
    record = c.fetchone()
    if record and record[0] == hash_password(password):
        return True
    return False

# -------------------------------
# APP CONFIG
# -------------------------------
st.set_page_config(
    page_title="IntelliShop – AI Price Comparison", 
    page_icon="🛒"
)

st.markdown("""
    <div style="text-align: center; font-size:28px; font-weight:bold; margin-bottom:20px;">
        🛒 Welcome to IntelliShop – AI Price Comparison
    </div>
""", unsafe_allow_html=True)

# -------------------------------
# AUTH FLOW
# -------------------------------
menu = st.radio("Select an option:", ["Login", "Sign Up"], horizontal=True)

# ---- LOGIN ----
if menu == "Login":
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if authenticate(username, password):
            st.session_state["authenticated"] = True
            st.session_state["username"] = username
            st.success("✅ Login successful!")
            st.switch_page("pages/2_PriceApp.py")
        else:
            st.error("❌ Invalid username or password")

# ---- SIGN UP ----
elif menu == "Sign Up":
    new_user = st.text_input("Choose a username")
    new_pass = st.text_input("Choose a password", type="password")
    confirm_pass = st.text_input("Confirm password", type="password")

    if st.button("Create Account"):
        if new_pass != confirm_pass:
            st.error("⚠️ Passwords do not match! Please re-enter.")
        elif add_user(new_user, new_pass):
            st.success("🎉 Account created successfully! Please login now.")
        else:
            st.error("⚠️ Username already exists. Choose another.")
