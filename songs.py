import os
import uuid
import datetime
import streamlit as st
import base64
import db

# Create directories
os.makedirs("songs", exist_ok=True)
os.makedirs("covers", exist_ok=True)


def _db():
    return db.get_db()

def upload_song(title, artist, lyrics, audio, cover):
    """Upload song and return file paths"""
    # Save audio file
    ap = os.path.join("songs", f"{uuid.uuid4()}_{audio.name}")
    with open(ap, "wb") as f:
        f.write(audio.read())

    # Save cover image (optional)
    cp = ""
    if cover:
        cp = os.path.join("covers", f"{uuid.uuid4()}_{cover.name}")
        with open(cp, "wb") as f:
            f.write(cover.read())

    # Insert into database
    conn, c = _db()
    c.execute("""
        INSERT INTO songs (title, artist, file_path, cover_path, lyrics, uploaded_at, plays, likes_count)
        VALUES (?,?,?,?,?,?,0,0)
    """, (title, artist, ap, cp, lyrics, str(datetime.datetime.now())))
    
    conn.commit()
    
    return ap, cp  # Return both file paths

def get_songs():
    """Get all songs"""
    conn, c = _db()
    return c.execute("SELECT * FROM songs ORDER BY uploaded_at DESC").fetchall()

def trending_songs():
    """Get top 10 trending songs"""
    conn, c = _db()
    return c.execute(
        "SELECT * FROM songs ORDER BY plays DESC LIMIT 10"
    ).fetchall()

def get_base64_audio(file_path):
    """Convert audio file to base64 for Streamlit"""
    if os.path.exists(file_path):
        try:
            with open(file_path, "rb") as f:
                return base64.b64encode(f.read()).decode()
        except Exception as e:
            st.error(f"Error reading audio: {e}")
    return None

def get_base64_image(file_path):
    """Convert image file to base64 for Streamlit"""
    if os.path.exists(file_path):
        try:
            with open(file_path, "rb") as f:
                return base64.b64encode(f.read()).decode()
        except Exception:
            return None
    return None

def display_song(song):
    """Display a single song with all media"""
    _, title, artist, audio_path, cover_path, lyrics, upload_date, plays, likes = song
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown(f"### 🎵 **{title}**")
        st.markdown(f"**👤 {artist}**")
        st.caption(f"📅 {upload_date} | ▶️ {plays} plays | ❤️ {likes} likes")
        
        # Display audio
        audio_b64 = get_base64_audio(audio_path)
        if audio_b64:
            st.audio(audio_b64, format='audio/mp3')
        else:
            st.error("❌ Audio file not found")
    
    with col2:
        # Display cover
        cover_b64 = get_base64_image(cover_path)
        if cover_b64:
            st.image(f"data:image/jpeg;base64,{cover_b64}", width=150)
        else:
            st.info("No cover art")
    
    # Lyrics
    with st.expander("📝 Lyrics", expanded=False):
        st.text_area("", lyrics, height=150, disabled=True)
    
    st.markdown("---")

