import streamlit as st
from config import setup_config, load_css, PRIMARY_COLOR, SECONDARY_COLOR
from db import init_db
from session import init_session
from auth import create_admin_user

# Initialize everything
setup_config()
init_session()
conn, c = init_db()
create_admin_user(c, conn)
from pages import PAGE_HANDLERS

# Initialize theme colors in session state
if 'theme_primary' not in st.session_state:
    st.session_state.theme_primary = PRIMARY_COLOR
if 'theme_secondary' not in st.session_state:
    st.session_state.theme_secondary = SECONDARY_COLOR

# Load CSS with dynamic colors
load_css(st.session_state.theme_primary, st.session_state.theme_secondary)

# Add global page styling
st.markdown("""
<style>
.page-title {
    font-size: 3em;
    font-weight: 700;
    background: linear-gradient(135deg, #1DB954, #00B4DB);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 30px;
    text-align: center;
}

.stat-card {
    background: linear-gradient(135deg, rgba(29,185,84,0.15), rgba(0,180,219,0.15));
    border: 1px solid rgba(29,185,84,0.2);
    border-radius: 15px;
    padding: 25px;
    text-align: center;
    transition: all 0.3s ease;
}

.stat-card:hover {
    border-color: #1DB954;
    box-shadow: 0 8px 25px rgba(29,185,84,0.2);
    transform: translateY(-5px);
}

.song-item {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 12px;
    padding: 15px;
    margin: 10px 0;
    transition: all 0.3s ease;
}

.song-item:hover {
    background: rgba(29,185,84,0.1);
    border-color: #1DB954;
    box-shadow: 0 5px 15px rgba(29,185,84,0.15);
}

.artist-card {
    background: linear-gradient(135deg, rgba(29,185,84,0.1), rgba(0,180,219,0.1));
    border: 1px solid rgba(29,185,84,0.2);
    border-radius: 15px;
    padding: 20px;
    text-align: center;
    transition: all 0.3s ease;
}

.artist-card:hover {
    border-color: #1DB954;
    box-shadow: 0 8px 25px rgba(29,185,84,0.2);
    transform: scale(1.03);
}

.playlist-card {
    background: linear-gradient(135deg, rgba(0,180,219,0.15), rgba(255,149,0,0.1));
    border: 1px solid rgba(0,180,219,0.2);
    border-radius: 15px;
    padding: 20px;
    transition: all 0.3s ease;
}

.playlist-card:hover {
    border-color: #00B4DB;
    box-shadow: 0 8px 25px rgba(0,180,219,0.2);
    transform: translateY(-5px);
}

.metric-value {
    font-size: 2.5em;
    font-weight: 700;
    color: #1DB954;
}

.metric-label {
    color: rgba(255,255,255,0.7);
    font-size: 0.95em;
}
</style>
""", unsafe_allow_html=True)

# =========================
# MENU
# =========================
st.sidebar.markdown("## 🎵 Soundora")
st.sidebar.markdown("---")

if 'menu_selection' not in st.session_state:
    st.session_state.menu_selection = None

# Define menu items with their colors and emojis
MENU_ITEMS = {
    "admin": [
        ("Dashboard", "#1DB954", "📊"),
        ("Add Song", "#00B4DB", "➕"),
        ("Manage Songs", "#FF6B6B", "🎵"),
        ("Users", "#9D4EDD", "👥"),
        ("Logout", "#FF6B6B", "🚪")
    ],
    "user": [
        ("Home", "#1DB954", "🏠"),
        ("Trending", "#FF6B6B", "🔥"),
        ("Liked Songs", "#FF1493", "❤️"),
        ("Playlists", "#00B4DB", "📁"),
        ("Profile", "#9D4EDD", "👤"),
        ("Artists", "#FF9500", "🎤"),
        ("Logout", "#FF6B6B", "🚪")
    ],
    "guest": [
        ("Login", "#1DB954", "🔐"),
        ("Register", "#00B4DB", "📝")
    ]
}

def render_colored_menu(menu_type):
    """Render menu with colored buttons"""
    items = MENU_ITEMS[menu_type]
    cols = st.sidebar.columns(2)
    
    for idx, (item, color, emoji) in enumerate(items):
        col = cols[idx % 2]
        
        with col:
            # Using custom HTML for better color control
            button_html = f"""
            <style>
            .menu-btn-{idx} {{
                background: {color} !important;
                color: white !important;
                border: none !important;
                padding: 10px 15px !important;
                border-radius: 8px !important;
                font-weight: 600 !important;
                cursor: pointer !important;
                width: 100% !important;
                text-align: center !important;
                transition: all 0.3s ease !important;
                display: block !important;
                font-size: 14px !important;
            }}
            .menu-btn-{idx}:hover {{
                transform: scale(1.05) !important;
                box-shadow: 0 4px 15px {color}40 !important;
            }}
            </style>
            """
            st.markdown(button_html, unsafe_allow_html=True)
            
            if st.button(f"{emoji} {item}", key=f"menu_{item}", use_container_width=True):
                st.session_state.menu_selection = item
                st.rerun()

if st.session_state.role == "admin":
    st.sidebar.markdown("### 🔐vvvvb Admin Menu")
    render_colored_menu("admin")
    menu = st.session_state.menu_selection
    
elif st.session_state.user_id:
    st.sidebar.markdown("### 👤 User Menu")
    render_colored_menu("user")
    menu = st.session_state.menu_selection
    
else:
    st.sidebar.markdown("### 🔑 Menu")
    render_colored_menu("guest")
    menu = st.session_state.menu_selection

st.sidebar.markdown("---")

st.sidebar.markdown("---")

if menu in PAGE_HANDLERS:
    PAGE_HANDLERS[menu](c, conn)
elif menu is None:
    st.info("Select a menu item from the sidebar to begin.")
else:
    st.warning("Menu not found. Please select an option.")
