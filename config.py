import streamlit as st
from PIL import Image
import requests
from io import BytesIO
import colorsys

# =========================
# 🎵 SOUNDORA - FULL SPOTIFY GREEN DESIGN SYSTEM UI
# =========================

# =========================
# ⚙️ PAGE CONFIG
# =========================
PAGE_TITLE = "Soundora"
PAGE_ICON = "🎵"
LAYOUT = "wide"

# =========================
# 🎨 DESIGN SYSTEM (GLOBAL THEME TOKENS) - SPOTIFY VIBE
# =========================
PRIMARY_COLOR = "#1DB954"  # Spotify Green
SECONDARY_COLOR = "#1ed760"  # Spotify Lime Green
BACKGROUND_COLOR = "#121212"  # Dark background
CARD_BG = "rgba(255,255,255,0.08)"
TEXT_COLOR = "rgba(255,255,255,0.9)"
MUTED_TEXT = "rgba(255,255,255,0.6)"
BORDER_COLOR = "rgba(29,185,84,0.2)"

# =========================
# 🎨 DYNAMIC COLOR EXTRACTION
# =========================

def extract_dominant_color(image_path):
    """Extract dominant color from image (supports URLs and local paths)"""
    try:
        # Load image
        if image_path.startswith('http'):
            response = requests.get(image_path, timeout=5)
            img = Image.open(BytesIO(response.content))
        else:
            img = Image.open(image_path)
        
        # Resize for faster processing
        img.thumbnail((100, 100))
        img = img.convert('RGB')
        
        # Get pixels and find most common color
        pixels = list(img.getdata())
        most_common = max(set(pixels), key=pixels.count)
        
        return most_common
    except:
        return (0, 255, 136)  # Default green fallback

def rgb_to_hex(rgb):
    """Convert RGB tuple to hex color"""
    return '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2])

def adjust_color_brightness(rgb, factor=1.2):
    """Adjust color brightness"""
    return tuple(int(min(255, c * factor)) for c in rgb)

def get_vibrant_colors_from_image(image_path):
    """Get a set of vibrant colors from image for dynamic theming"""
    try:
        dominant = extract_dominant_color(image_path)
        
        # Convert RGB to HSL to work with vibrant colors
        h, l, s = colorsys.rgb_to_hls(dominant[0]/255, dominant[1]/255, dominant[2]/255)
        
        # Constrain lightness (0.3 to 0.8) to avoid too dark or too light colors
        # This ensures the color is vibrant and readable
        if l < 0.3:
            l = 0.4
        elif l > 0.8:
            l = 0.6
        
        # Boost saturation for more vibrant colors
        s = min(1.0, s * 1.3)
        
        # Convert back to RGB
        r, g, b = colorsys.hls_to_rgb(h, l, s)
        primary = (int(r * 255), int(g * 255), int(b * 255))
        
        # Create secondary (slightly lighter)
        l_secondary = min(l + 0.1, 0.8)
        r2, g2, b2 = colorsys.hls_to_rgb(h, l_secondary, s)
        secondary = (int(r2 * 255), int(g2 * 255), int(b2 * 255))
        
        return {
            'primary': rgb_to_hex(primary),
            'secondary': rgb_to_hex(secondary),
            'dominant': rgb_to_hex(primary)
        }
    except:
        return {
            'primary': PRIMARY_COLOR,
            'secondary': SECONDARY_COLOR,
            'dominant': PRIMARY_COLOR
        }

# =========================
# ⚙️ CONFIG
# =========================

def setup_config():
    st.set_page_config(
        page_title=PAGE_TITLE,
        page_icon=PAGE_ICON,
        layout=LAYOUT,
        initial_sidebar_state="expanded"
    )

# =========================
# 🎨 CSS STYLING WITH DYNAMIC COLORS
# =========================

def get_dynamic_css(primary_color=PRIMARY_COLOR, secondary_color=SECONDARY_COLOR):
    """Generate dynamic CSS with custom color properties"""
    return f"""
<style>
:root {{
    --primary-color: {primary_color};
    --secondary-color: {secondary_color};
    --background-color: {BACKGROUND_COLOR};
    --card-bg: {CARD_BG};
    --text-color: {TEXT_COLOR};
    --muted-text: {MUTED_TEXT};
    --border-color: {BORDER_COLOR};
}}

@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');

* {{
    font-family: 'Poppins', sans-serif;
    transition: color 0.3s ease, border-color 0.3s ease, background-color 0.3s ease;
}}

/* BACKGROUND */
.stApp {{
    background: var(--background-color) !important;
    overflow-x: hidden;
}}

.stApp::before {{
    display: none;
}}

/* MAIN CONTAINER */
.block-container {{
    padding: 2rem;
    max-width: 1400px;
    position: relative;
    z-index: 2;
}}

/* SIDEBAR */
section[data-testid="stSidebar"] {{
    background: #0f0f0f;
    border-right: 1px solid var(--border-color);
    transition: border-color 0.3s ease;
}}

/* TEXT */
h1, h2, h3 {{
    color: white !important;
    font-weight: 700;
    text-shadow: none;
    transition: color 0.3s ease;
}}

h1 {{
    color: white !important;
}}

h2 {{
    color: var(--primary-color) !important;
}}

h3 {{
    color: var(--primary-color) !important;
}}

p, span, label {{
    color: var(--text-color);
}}

small {{
    color: var(--muted-text);
}}

/* CARD */
.card {{
    background: #1a1a1a;
    border: 1px solid var(--border-color);
    padding: 18px;
    border-radius: 12px;
    backdrop-filter: blur(10px);
    transition: 0.3s ease;
    color: var(--text-color);
}}

.card:hover {{
    border: 1px solid var(--primary-color);
    box-shadow: 0 0 20px rgba(29,185,84,0.2);
    transform: translateY(-3px);
    background: #222222;
}}

/* LYRICS BOX */
.lyrics-box {{
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 14px;
    padding: 18px;
    color: rgba(255,255,255,0.95);
    line-height: 1.6;
    white-space: pre-wrap;
    overflow-wrap: break-word;
    font-family: 'Poppins', sans-serif;
}}

.lyrics-box strong {{
    color: #1DB954;
}}

/* BUTTON */
.stButton > button {{
    background: linear-gradient(90deg, var(--primary-color), var(--secondary-color));
    color: black;
    font-weight: 700;
    border-radius: 14px;
    border: none;
    padding: 0.55rem 1.2rem;
    transition: 0.3s ease;
}}

.stButton > button:hover {{
    transform: scale(1.06);
    box-shadow: 0 12px 30px rgba(29,185,84,0.25);
}}

/* COLORED MENU BUTTONS */
button[key*="admin_Dashboard"],
button[key*="user_Home"],
button[key*="guest_Login"] {{
    background: #1DB954 !important;
    color: white !important;
}}

button[key*="admin_Add"],
button[key*="user_Playlists"],
button[key*="guest_Register"] {{
    background: #00B4DB !important;
    color: white !important;
}}

button[key*="admin_Manage"],
button[key*="user_Trending"],
button[key*="admin_Logout"],
button[key*="user_Logout"] {{
    background: #FF6B6B !important;
    color: white !important;
}}

button[key*="admin_Users"],
button[key*="user_Profile"] {{
    background: #9D4EDD !important;
    color: white !important;
}}

button[key*="user_Liked"] {{
    background: #FF1493 !important;
    color: white !important;
}}

button[key*="user_Artists"] {{
    background: #FF9500 !important;
    color: white !important;
}}

/* INPUT */
input {{
    border-radius: 12px !important;
    border: 1px solid var(--border-color) !important;
    background: #1a1a1a !important;
    color: white !important;
    transition: border-color 0.3s ease;
}}

/* MENU BUTTON COLORS - SIDEBAR BUTTONS */
.stSidebar div[data-testid="stColumn"]:nth-child(1) .stButton > button {{ background: #1DB954 !important; color: white !important; }}
.stSidebar div[data-testid="stColumn"]:nth-child(2) .stButton > button {{ background: #FF6B6B !important; color: white !important; }}

/* Alternative approach - Color buttons by position within sidebar */
.stSidebar section > div > div:nth-child(5) .stButton > button {{ background: #1DB954 !important; }} /* Home/Dashboard */
.stSidebar section > div > div:nth-child(6) .stButton > button {{ background: #FF6B6B !important; }} /* Trending/Manage */
.stSidebar section > div > div:nth-child(7) .stButton > button {{ background: #FF1493 !important; }} /* Liked Songs */
.stSidebar section > div > div:nth-child(8) .stButton > button {{ background: #00B4DB !important; }} /* Playlists/Add */
.stSidebar section > div > div:nth-child(9) .stButton > button {{ background: #9D4EDD !important; }} /* Profile/Users */
.stSidebar section > div > div:nth-child(10) .stButton > button {{ background: #FF9500 !important; }} /* Artists */
.stSidebar section > div > div:nth-child(11) .stButton > button {{ background: #FF6B6B !important; }} /* Logout */

/* SCROLLBAR */
::-webkit-scrollbar {{ width: 8px; }}
::-webkit-scrollbar-thumb {{ background: var(--primary-color); border-radius: 10px; transition: background 0.3s ease; }}
::-webkit-scrollbar-track {{ background: rgba(0,0,0,0.5); }}
</style>
"""

CUSTOM_CSS = get_dynamic_css()

# =========================
# 🎧 MENU
# =========================
USER_MENU = ["Home", "Trending", "Search", "Playlists", "Artists", "Profile"]

# =========================
# 🎨 LOAD CSS
# =========================

def load_css(primary_color=None, secondary_color=None):
    """Load CSS with optional dynamic colors"""
    if primary_color and secondary_color:
        css = get_dynamic_css(primary_color, secondary_color)
    else:
        css = CUSTOM_CSS
    st.markdown(css, unsafe_allow_html=True)

def update_theme_from_cover(cover_path):
    """Update theme colors based on cover image"""
    if not cover_path:
        return
    
    colors = get_vibrant_colors_from_image(cover_path)
    
    if 'theme_primary' not in st.session_state:
        st.session_state.theme_primary = colors['primary']
        st.session_state.theme_secondary = colors['secondary']
    else:
        st.session_state.theme_primary = colors['primary']
        st.session_state.theme_secondary = colors['secondary']
    
    # Load the new CSS with dynamic colors
    load_css(colors['primary'], colors['secondary'])

def reset_theme():
    """Reset to default theme"""
    st.session_state.theme_primary = PRIMARY_COLOR
    st.session_state.theme_secondary = SECONDARY_COLOR
    load_css(PRIMARY_COLOR, SECONDARY_COLOR)

# =========================
# 🧭 SIDEBAR
# =========================

def sidebar_ui():
    with st.sidebar:
        st.title("🎵 Soundora")
        st.markdown("---")

        page = st.radio("Navigate", USER_MENU)

        st.markdown("---")
        st.subheader("🎶 Library")
        st.write("❤️ Liked Songs")
        st.write("⏱ Recently Played")
        st.write("📁 Playlists")

        st.markdown("---")
        st.caption("💚 Green Spotify UI System")

        return page

# =========================
# 🏠 HOME
# =========================

def home_ui():
    st.title("Welcome back 🎧")
    st.markdown("### ✨ Your Mixes")

    cols = st.columns(4)
    for i, col in enumerate(cols):
        with col:
            st.markdown(f"""
            <div class='card'>
                <h3>🔥 Mix {i+1}</h3>
                <p>Focus • Chill • Night drive</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 🔥 Trending")

    cols2 = st.columns(3)
    for i, col in enumerate(cols2):
        with col:
            st.markdown(f"""
            <div class='card'>
                <h3>🎵 Hit {i+1}</h3>
                <p>Global charts • Viral</p>
            </div>
            """, unsafe_allow_html=True)

# =========================
# 🔍 SEARCH
# =========================

def search_ui():
    st.title("🔍 Search Music")

    query = st.text_input("Search songs, artists...")

    if query:
        st.markdown(f"### Results: **{query}**")

        for i in range(6):
            st.markdown(f"""
            <div class='card'>
                <h3>🎧 {query} {i+1}</h3>
                <p>Artist • Album • Genre</p>
            </div>
            """, unsafe_allow_html=True)


# =========================
# 🧭 NAVIGATION OPTIONS
# =========================
MENU_OPTIONS = ["Home", "Search", "Library", "Liked Songs"]

ADMIN_MENU = ["Dashboard", "Add Song", "Manage Songs", "Users", "Logout"]
USER_MENU = ["Home", "Trending", "Liked Songs", "Playlists", "Profile", "Artists", "Logout"]
GUEST_MENU = ["Login", "Register"]

# =========================
# 📁 DIRECTORY PATHS
# =========================
SONG_DIR = "songs"
COVER_DIR = "covers"
PLAYLIST_COVER_DIR = "playlist_covers"
