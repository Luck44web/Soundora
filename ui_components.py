import streamlit as st
import os
from PIL import Image
from likes import is_liked, toggle_like
from history import log_play
from config import update_theme_from_cover
from videos import increment_video_views, get_videos_by_artist

# =========================
# 🎵 SONG UI (HOME STYLE GLOBAL)
# =========================
def render_song_card(s, c, conn):
    st.divider()

    # COVER
    if s[4] and os.path.exists(s[4]):
        try:
            img = Image.open(s[4])
            img = img.resize((220, 220))
            st.image(img)
        except:
            st.warning("Invalid image file")

    st.subheader(f"{s[1]} - {s[2]}")

    # PLAY
    play_key = f"play_{s[0]}"
    if play_key not in st.session_state:
        st.session_state[play_key] = False

    if st.button("▶ Play", key=f"p{s[0]}"):
        st.session_state[play_key] = True
        c.execute("UPDATE songs SET plays = plays + 1 WHERE id=?", (s[0],))
        conn.commit()
        # Log play in history if user is logged in
        if st.session_state.user_id:
            log_play(st.session_state.user_id, s[0])
        
        # Update theme colors based on cover image (Spotify-style)
        if s[4]:
            update_theme_from_cover(s[4])
            st.rerun()

    if st.session_state[play_key]:
        st.audio(s[3])

    # LYRICS
    with st.expander("📝 Lyrics"):
        lyrics_text = s[5] if s[5] else "No lyrics available"
        st.markdown(f"<div class='lyrics-box'>{lyrics_text}</div>", unsafe_allow_html=True)

    # MUSIC VIDEOS
    artist_videos = get_videos_by_artist(s[2])
    if artist_videos:
        st.subheader("🎬 Music Videos")
        for video in artist_videos:
            play_key = f"video_play_{video[0]}"
            if play_key not in st.session_state:
                st.session_state[play_key] = False

            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"**{video[1]}**")
            with col2:
                if st.button("▶️ Play", key=f"video_button_{video[0]}"):
                    increment_video_views(video[0])
                    st.session_state[play_key] = True
                    st.rerun()

            if st.session_state.get(play_key):
                st.video(video[3])
                if video[5]:
                    st.markdown("**📝 Description:**")
                    st.markdown(video[5])

    # LIKE
    if st.session_state.user_id:
        liked = is_liked(c, st.session_state.user_id, s[0])

        if liked:
            if st.button("💔 Unlike", key=f"ul{s[0]}"):
                toggle_like(c, conn, st.session_state.user_id, s[0])
                st.rerun()
        else:
            if st.button("❤️ Like", key=f"l{s[0]}"):
                toggle_like(c, conn, st.session_state.user_id, s[0])
                st.rerun()


# =========================
# 🎬 VIDEO UI - MUSIC VIDEOS
# =========================
def render_video_card(v):
    """Render a music video card with thumbnail and play button"""
    st.divider()
    
    st.subheader(f"🎬 {v[1]}")
    st.markdown(f"**Artist:** {v[2]}")
    
    # PLAY
    play_key = f"play_video_{v[0]}"
    if play_key not in st.session_state:
        st.session_state[play_key] = False

    if st.button("▶ Play", key=f"pv{v[0]}"):
        st.session_state[play_key] = True
        increment_video_views(v[0])
        st.rerun()

    if st.session_state[play_key]:
        st.video(v[3])
        # Show description below the video
        if v[5]:
            st.markdown("**📝 Description:**")
            st.markdown(v[5])
    
    # STATS
    st.caption(f"👁️ {v[7]:,} views | ❤️ {v[8]} likes")