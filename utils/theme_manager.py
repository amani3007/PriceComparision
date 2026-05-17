# # utils/theme_manager.py
# import streamlit as st

# def apply_theme(theme: str = "Light"):
#     """
#     Apply Light or Dark theme to Streamlit app dynamically.
#     Call this at the top of each Streamlit page.
#     """
#     if theme == "Dark":
#         st.markdown("""
#         <style>
#         .stApp { background-color: #0E1117; color: #FFFFFF; }
#         .stButton>button { background-color: #1ABC9C; color: white; border: none; }
#         .stTextInput>div>div>input { background-color: #1C1F26; color: white; }
#         .stDataFrame div { color: white; background-color: #0E1117 !important; }
#         .stSelectbox>div>div>select { background-color: #1C1F26; color: white; }
#         </style>
#         """, unsafe_allow_html=True)
#     else:  # Light theme
#         st.markdown("""
#         <style>
#         .stApp { background-color: #FFFFFF; color: #262730; }
#         .stButton>button { background-color: #4B8BBE; color: white; border: none; }
#         .stTextInput>div>div>input { background-color: #F0F2F6; color: black; }
#         .stDataFrame div { color: black; background-color: #FFFFFF !important; }
#         .stSelectbox>div>div>select { background-color: #FFFFFF; color: black; }
#         </style>
#         """, unsafe_allow_html=True)

# def theme_selector():
#     """
#     Add a sidebar radio for selecting theme.
#     Returns the selected theme string.
#     """
#     theme_choice = st.sidebar.radio("🌗 Choose Theme", ["Light", "Dark"], index=0)
#     apply_theme(theme_choice)
#     return theme_choice


import streamlit as st

def apply_theme(theme: str = "Dark"):
    """
    Apply Light or Dark theme to Streamlit app dynamically.
    Call this at the top of each Streamlit page.
    """
    if theme == "Dark":
        st.markdown("""
        <style>
        .stApp { background-color: #0E1117; color: #FFFFFF; }
        .stButton>button { background-color: #1ABC9C; color: white; border: none; }
        .stTextInput>div>div>input { background-color: #1C1F26; color: white; border: 1px solid #444; }
        .stDataFrame div { color: white; background-color: #0E1117 !important; }
        .stSelectbox>div>div>select { background-color: #1C1F26; color: white; border: 1px solid #444; }
        </style>
        """, unsafe_allow_html=True)
    else:  # Light theme
        st.markdown("""
        <style>
        .stApp { background-color: #F8F9FB; color: #111111; }
        .stButton>button { background-color: #4B8BBE; color: white; border: none; }
        .stTextInput>div>div>input { background-color: #FFFFFF; color: #111111; border: 1px solid #999; }
        .stDataFrame div { color: #111111; background-color: #FFFFFF !important; }
        .stSelectbox>div>div>select { background-color: #FFFFFF; color: #111111; border: 1px solid #999; }
        </style>
        """, unsafe_allow_html=True)

def theme_selector():
    """
    Add a sidebar radio for selecting theme.
    Returns the selected theme string.
    Default theme = Dark
    """
    theme_choice = st.sidebar.radio("🌗 Choose Theme", ["Light", "Dark"], index=1)
    apply_theme(theme_choice)
    return theme_choice

