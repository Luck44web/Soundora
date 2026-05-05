import streamlit as st
from datetime import datetime as dt
import os
import uuid

from auth import hash_pw, check_pw
from likes import toggle_like
from follows import toggle_follow, is_following
from ui_components import render_song_card
from history import log_play, get_user_play_history, get_user_most_played_songs
from artists import (
    get_artist_songs, get_artist_stats, get_artist_followers,
    is_artist_followed, toggle_artist_follow, get_top_artists,
    get_artist_top_songs
)
from videos import upload_video, get_videos, delete_video, increment_video_views


def open_add_to_playlist(song_id):
    """Start the add-to-playlist flow for a specific song."""
    st.session_state.playlist_add_target = song_id
    st.rerun()


def render_add_to_playlist_panel(c, conn):
    target = st.session_state.get("playlist_add_target")
    if not target:
        return

    if not st.session_state.user_id:
        st.warning("Log in to add songs to a playlist.")
        if st.button("Cancel", key="playlist_add_cancel"):
            st.session_state.playlist_add_target = None
            st.rerun()
        return

    song = c.execute("SELECT title, artist FROM songs WHERE id=?", (target,)).fetchone()
    if not song:
        st.error("Song not found.")
        st.session_state.playlist_add_target = None
        return

    st.markdown(f"### Add to Playlist: **{song[0]}** — {song[1]}")
    playlists = c.execute(
        "SELECT id, name FROM playlists WHERE user_id=? ORDER BY created_at DESC",
        (st.session_state.user_id,)
    ).fetchall()

    if not playlists:
        st.info("You have no playlists yet. Create one on the Playlists page and try again.")
        if st.button("Cancel", key="playlist_add_cancel"):
            st.session_state.playlist_add_target = None
            st.rerun()
        return

    selected_playlist = st.selectbox(
        "Choose playlist",
        playlists,
        format_func=lambda x: x[1],
        key=f"playlist_add_select_{target}"
    )

    if st.button("Add to playlist", key=f"playlist_add_confirm_{target}", use_container_width=True):
        playlist_id = selected_playlist[0]
        exists = c.execute(
            "SELECT 1 FROM playlist_songs WHERE playlist_id=? AND song_id=?",
            (playlist_id, target)
        ).fetchone()

        if exists:
            st.warning("This song is already in the selected playlist.")
        else:
            c.execute(
                "INSERT INTO playlist_songs (playlist_id, song_id) VALUES (?, ?)",
                (playlist_id, target)
            )
            conn.commit()
            st.success(f"Added **{song[0]}** to **{selected_playlist[1]}**")
            st.session_state.playlist_add_target = None
            st.rerun()

    if st.button("Cancel", key=f"playlist_add_cancel_{target}", use_container_width=True):
        st.session_state.playlist_add_target = None
        st.rerun()

    st.markdown("---")


def page_logout(c, conn):
    st.session_state.user_id = None
    st.session_state.username = None
    st.session_state.role = None
    st.rerun()


def page_register(c, conn):
    st.markdown("""
    <style>
    .auth-container {
        max-width: 450px;
        margin: 60px auto;
        padding: 40px;
        background: linear-gradient(135deg, rgba(29,185,84,0.1), rgba(0,180,219,0.1));
        border: 1px solid rgba(29,185,84,0.2);
        border-radius: 20px;
        backdrop-filter: blur(10px);
    }
    .auth-title {
        text-align: center;
        font-size: 2.5em;
        margin-bottom: 10px;
        background: linear-gradient(135deg, #1DB954, #00B4DB);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 700;
    }
    .auth-subtitle {
        text-align: center;
        color: rgba(255,255,255,0.7);
        margin-bottom: 30px;
        font-size: 1em;
    }
    .form-divider {
        margin: 30px 0;
        border: none;
        border-top: 1px solid rgba(255,255,255,0.1);
    }
    </style>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown('<div class="auth-container">', unsafe_allow_html=True)
        st.markdown('<div class="auth-title">📝 Create Account</div>', unsafe_allow_html=True)
        st.markdown('<div class="auth-subtitle">Join Soundora & Discover Music</div>', unsafe_allow_html=True)
        st.markdown('<div class="form-divider"></div>', unsafe_allow_html=True)

        u = st.text_input("👤 Username", placeholder="Choose your username")
        p = st.text_input("🔐 Password", type="password", placeholder="Create a strong password")
        p_confirm = st.text_input("🔐 Confirm Password", type="password", placeholder="Confirm your password")

        st.markdown('<div class="form-divider"></div>', unsafe_allow_html=True)

        col_btn1, col_btn2 = st.columns(2)

        with col_btn1:
            if st.button("✨ Create Account", use_container_width=True):
                if not u or not p or not p_confirm:
                    st.error("❌ All fields are required")
                elif p != p_confirm:
                    st.error("❌ Passwords don't match")
                elif len(p) < 6:
                    st.error("❌ Password must be at least 6 characters")
                else:
                    try:
                        c.execute(
                            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                            (u, hash_pw(p), "user")
                        )
                        conn.commit()
                        st.success("✅ Account created! Please login.")
                        st.balloons()
                    except:
                        st.error("❌ Username already exists")

        with col_btn2:
            if st.button("← Back", use_container_width=True):
                st.session_state.menu_selection = "Login"
                st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)


def page_login(c, conn):
    st.markdown("""
    <style>
    .auth-container {
        max-width: 450px;
        margin: 80px auto;
        padding: 40px;
        background: linear-gradient(135deg, rgba(29,185,84,0.1), rgba(0,180,219,0.1));
        border: 1px solid rgba(29,185,84,0.2);
        border-radius: 20px;
        backdrop-filter: blur(10px);
        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
    }
    .auth-title {
        text-align: center;
        font-size: 2.8em;
        margin-bottom: 10px;
        background: linear-gradient(135deg, #1DB954, #00B4DB);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 700;
    }
    .auth-subtitle {
        text-align: center;
        color: rgba(255,255,255,0.7);
        margin-bottom: 35px;
        font-size: 1.05em;
    }
    .form-divider {
        margin: 30px 0;
        border: none;
        border-top: 1px solid rgba(255,255,255,0.1);
    }
    .login-btn {
        background: linear-gradient(135deg, #1DB954, #1ed760) !important;
        color: black !important;
        font-weight: 700 !important;
        padding: 12px !important;
        border-radius: 12px !important;
        font-size: 16px !important;
        transition: all 0.3s ease !important;
    }
    </style>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown('<div class="auth-container">', unsafe_allow_html=True)
        st.markdown('<div class="auth-title">🎵 Soundora</div>', unsafe_allow_html=True)
        st.markdown('<div class="auth-subtitle">Welcome Back! Sign in to continue</div>', unsafe_allow_html=True)
        st.markdown('<div class="form-divider"></div>', unsafe_allow_html=True)

        u = st.text_input("👤 Username", placeholder="Enter your username")
        p = st.text_input("🔐 Password", type="password", placeholder="Enter your password")

        st.markdown('<div class="form-divider"></div>', unsafe_allow_html=True)

        if st.button("🚀 Login", use_container_width=True):
            if not u or not p:
                st.error("❌ Please fill in all fields")
            else:
                user = c.execute("SELECT * FROM users WHERE username=?", (u,)).fetchone()
                if user and check_pw(p, user[2]):
                    st.session_state.user_id = user[0]
                    st.session_state.username = user[1]
                    st.session_state.role = user[3]
                    st.success(f"✅ Welcome back, {user[1]}! 🎉")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("❌ Invalid username or password")

        st.markdown("---")
        st.markdown("### Don't have an account?")
        if st.button("📝 Create one now →", use_container_width=True):
            st.session_state.menu_selection = "Register"
            st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)


def page_dashboard(c, conn):
    st.markdown('<h1 class="page-title">📊 Admin Dashboard</h1>', unsafe_allow_html=True)
    st.markdown("---")

    songs_count = c.execute("SELECT COUNT(*) FROM songs").fetchone()[0]
    users_count = c.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    total_plays = c.execute("SELECT SUM(plays) FROM songs").fetchone()[0] or 0
    total_likes = c.execute("SELECT SUM(likes_count) FROM songs").fetchone()[0] or 0

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div style="font-size: 2em; margin-bottom: 10px;">🎵</div>
            <div class="metric-value">{songs_count}</div>
            <div class="metric-label">Total Songs</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div style="font-size: 2em; margin-bottom: 10px;">👥</div>
            <div class="metric-value">{users_count}</div>
            <div class="metric-label">Users</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="stat-card">
            <div style="font-size: 2em; margin-bottom: 10px;">▶️</div>
            <div class="metric-value">{total_plays:,}</div>
            <div class="metric-label">Total Plays</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="stat-card">
            <div style="font-size: 2em; margin-bottom: 10px;">❤️</div>
            <div class="metric-value">{total_likes:,}</div>
            <div class="metric-label">Total Likes</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🔥 Most Played Songs")
        most_played = c.execute("SELECT id, title, artist, plays FROM songs ORDER BY plays DESC LIMIT 5").fetchall()
        for idx, (sid, title, artist, plays) in enumerate(most_played, 1):
            st.markdown(f"**{idx}. {title}** - {artist}\n▶️ {plays} plays")

    with col2:
        st.subheader("❤️ Most Liked Songs")
        most_liked = c.execute("SELECT id, title, artist, likes_count FROM songs ORDER BY likes_count DESC LIMIT 5").fetchall()
        for idx, (sid, title, artist, likes) in enumerate(most_liked, 1):
            st.markdown(f"**{idx}. {title}** - {artist}\n❤️ {likes} likes")


def page_add_song(c, conn):
    st.markdown('<h1 class="page-title">➕ Add New Song</h1>', unsafe_allow_html=True)
    st.markdown("---")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("📝 Song Details")
        t = st.text_input("🎵 Song Title", placeholder="Enter song title")
        a = st.text_input("🎤 Artist Name", placeholder="Enter artist name")
        ly = st.text_area("📜 Lyrics", placeholder="Enter lyrics (optional)", height=150)
        
        # Music Video Button
        if st.button("🎬 Add Music Video", use_container_width=True):
            st.session_state.menu_selection = "Add Video"
            st.rerun()

    with col2:
        st.subheader("📎 Media")
        audio = st.file_uploader("🔊 Upload Audio (MP3)", type=["mp3"])
        cover = st.file_uploader("🖼️ Upload Cover Art", type=["png", "jpg", "jpeg"])

        st.markdown("---")
        st.subheader("🎬 Optional Music Video")
        video_file = st.file_uploader("📹 Upload Music Video", type=["mp4", "mov", "m4v", "webm", "avi"])
        video_desc = st.text_area("📝 Video Description", placeholder="Enter video description (optional)", height=120)

    st.markdown("---")

    if st.button("✨ Upload Song", use_container_width=True):
        if not t or not a or not audio:
            st.error("❌ Please fill title, artist, and upload an audio file")
        else:
            try:
                ap = os.path.join("songs", f"{uuid.uuid4()}_{audio.name}")
                with open(ap, "wb") as f:
                    f.write(audio.read())

                cp = ""
                if cover:
                    cp = os.path.join("covers", f"{uuid.uuid4()}_{cover.name}")
                    with open(cp, "wb") as f:
                        f.write(cover.read())

                c.execute("""
                INSERT INTO songs VALUES (NULL,?,?,?,?,?,?,0,0)
                """, (t, a, ap, cp, ly, str(dt.now())))
                conn.commit()

                if video_file:
                    upload_video(t, a, video_desc, video_file, None)

                st.success("✅ Song uploaded successfully! 🎉")
                if video_file:
                    st.success("✅ Music video uploaded successfully too! 🎬")
                st.balloons()
            except Exception as e:
                st.error(f"❌ Upload failed: {str(e)}")


def page_add_video(c, conn):
    st.markdown('<h1 class="page-title">🎬 Add New Music Video</h1>', unsafe_allow_html=True)
    st.markdown("---")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("🎥 Video Details")
        t = st.text_input("🎵 Video Title", placeholder="Enter music video title")
        a = st.text_input("🎤 Artist Name", placeholder="Enter artist name")
        desc = st.text_area("📝 Description", placeholder="Enter video description (optional)", height=150)

    with col2:
        st.subheader("📎 Media")
        video_file = st.file_uploader("📹 Upload Video", type=["mp4", "mov", "m4v", "webm", "avi"])
        thumbnail = st.file_uploader("🖼️ Upload Thumbnail", type=["png", "jpg", "jpeg"])

    st.markdown("---")

    if st.button("✨ Upload Video", use_container_width=True):
        if not t or not a or not video_file:
            st.error("❌ Please fill title, artist, and upload a video file")
        else:
            try:
                upload_video(t, a, desc, video_file, thumbnail)
                st.success("✅ Music video uploaded successfully! 🎉")
                st.balloons()
            except Exception as e:
                st.error(f"❌ Upload failed: {str(e)}")


def page_manage_songs(c, conn):
    st.markdown('<h1 class="page-title">🎵 Manage Songs</h1>', unsafe_allow_html=True)
    st.markdown("---")

    songs = c.execute("SELECT * FROM songs").fetchall()

    if songs:
        st.subheader(f"📊 Total Songs: {len(songs)}")

        for s in songs:
            with st.container():
                col1, col2, col3 = st.columns([3, 1, 1])

                with col1:
                    st.markdown(f"""
                    <div class="song-item">
                        <h4>{s[1]}</h4>
                        <p style="color: rgba(255,255,255,0.7);">{s[2]}</p>
                        <small>▶️ {s[7]} plays | ❤️ {s[8]} likes</small>
                    </div>
                    """, unsafe_allow_html=True)

                with col2:
                    if st.button("🔊 Play", key=f"manage_play_{s[0]}", use_container_width=True):
                        st.audio(s[3])

                with col3:
                    if st.button("🗑️ Delete", key=f"manage_del_{s[0]}", use_container_width=True):
                        try:
                            c.execute("DELETE FROM songs WHERE id=?", (s[0],))
                            conn.commit()
                            st.success("Deleted!")
                            st.rerun()
                        except:
                            st.error("Error deleting song")
    else:
        st.info("No songs found. Upload some songs first!")


def page_manage_videos(c, conn):
    st.markdown('<h1 class="page-title">🎬 Manage Music Videos</h1>', unsafe_allow_html=True)
    st.markdown("---")

    videos = get_videos()

    if videos:
        st.subheader(f"📊 Total Videos: {len(videos)}")

        for v in videos:
            with st.container():
                col1, col2, col3 = st.columns([3, 1, 1])

                with col1:
                    st.markdown(f"""
                    <div class="song-item">
                        <h4>{v[1]}</h4>
                        <p style="color: rgba(255,255,255,0.7);">{v[2]}</p>
                        <p style="color: rgba(255,255,255,0.7);">{v[5]}</p>
                        <small>👁️ {v[7]} views | ❤️ {v[8]} likes</small>
                    </div>
                    """, unsafe_allow_html=True)

                with col2:
                    if st.button("▶️ Play", key=f"manage_video_play_{v[0]}", use_container_width=True):
                        increment_video_views(v[0])
                        st.video(v[3])

                with col3:
                    if st.button("🗑️ Delete", key=f"manage_video_del_{v[0]}", use_container_width=True):
                        if delete_video(v[0]):
                            st.success("Deleted video successfully!")
                            st.rerun()
                        else:
                            st.error("Error deleting video")
    else:
        st.info("No videos found. Upload some music videos first!")


def page_users(c, conn):
    st.markdown('<h1 class="page-title">👥 Users</h1>', unsafe_allow_html=True)
    st.markdown("---")

    users = c.execute("SELECT id, username FROM users").fetchall()
    st.subheader(f"👤 Total Users: {len(users)}")

    cols = st.columns(2)

    for idx, u in enumerate(users):
        with cols[idx % 2]:
            followers = c.execute("""
                SELECT COUNT(*) FROM follows WHERE following_id=?
            """, (u[0],)).fetchone()[0]

            st.markdown(f"""
            <div class="stat-card">
                <div style="font-size: 2em; margin-bottom: 10px;">👤</div>
                <h3>{u[1]}</h3>
                <p style="color: rgba(255,255,255,0.7); margin: 10px 0;">👥 {followers} followers</p>
            </div>
            """, unsafe_allow_html=True)

            if u[0] != st.session_state.user_id and st.session_state.user_id:
                if is_following(c, st.session_state.user_id, u[0]):
                    if st.button("➖ Unfollow", key=f"unf{u[0]}", use_container_width=True):
                        toggle_follow(c, conn, st.session_state.user_id, u[0])
                        st.rerun()
                else:
                    if st.button("➕ Follow", key=f"fol{u[0]}", use_container_width=True):
                        toggle_follow(c, conn, st.session_state.user_id, u[0])
                        st.rerun()


def page_profile(c, conn):
    user_id = st.session_state.user_id
    if not user_id:
        st.warning("Please login to view your profile.")
        return

    username = c.execute(
        "SELECT username FROM users WHERE id=?",
        (user_id,)
    ).fetchone()[0]

    st.markdown(f'<h1 class="page-title">👤 {username}</h1>', unsafe_allow_html=True)
    st.markdown("---")

    followers = c.execute("""
        SELECT COUNT(*) FROM follows WHERE following_id=?
    """, (user_id,)).fetchone()[0]

    following = c.execute("""
        SELECT COUNT(*) FROM follows WHERE follower_id=?
    """, (user_id,)).fetchone()[0]

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div style="font-size: 2em; margin-bottom: 10px;">👥</div>
            <div class="metric-value">{followers}</div>
            <div class="metric-label">Followers</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div style="font-size: 2em; margin-bottom: 10px;">➡️</div>
            <div class="metric-value">{following}</div>
            <div class="metric-label">Following</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        liked_count = c.execute("SELECT COUNT(*) FROM likes WHERE user_id=?", (user_id,)).fetchone()[0]
        st.markdown(f"""
        <div class="stat-card">
            <div style="font-size: 2em; margin-bottom: 10px;">❤️</div>
            <div class="metric-value">{liked_count}</div>
            <div class="metric-label">Liked Songs</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    tab1, tab2, tab3 = st.tabs(["🎵 Play History", "🏆 Most Played", "📊 Stats"])

    with tab1:
        st.subheader("⏱️ Recent Plays")
        history = get_user_play_history(user_id, limit=50)
        if history:
            for idx, song in enumerate(history):
                song_id, title, artist, cover_path, played_at = song
                col1, col2, col3 = st.columns([4, 1, 1])
                with col1:
                    st.markdown(f"**{title}** - {artist}")
                    st.caption(f"🕐 {played_at[:19]}")
                with col2:
                    if st.button("▶️ Play", key=f"play_history_{idx}_{song_id}", use_container_width=True):
                        log_play(user_id, song_id)
                        st.rerun()
                with col3:
                    if st.button("❤️", key=f"like_history_{idx}_{song_id}", use_container_width=True):
                        toggle_like(c, conn, user_id, song_id)
                        st.rerun()
                st.divider()
        else:
            st.info("No play history yet")

    with tab2:
        st.subheader("🏆 Your Most Played")
        user_songs = get_user_most_played_songs(user_id, limit=20)
        if user_songs:
            for idx, song in enumerate(user_songs, 1):
                song_id, title, artist, cover_path, play_count = song
                col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                with col1:
                    st.markdown(f"**{idx}. {title}** - {artist}")
                    st.caption(f"▶️ {play_count} times")
                with col2:
                    if st.button("▶️", key=f"play_user_{song_id}", use_container_width=True):
                        log_play(user_id, song_id)
                        st.rerun()
                with col3:
                    if st.button("❤️", key=f"like_user_{song_id}", use_container_width=True):
                        toggle_like(c, conn, user_id, song_id)
                        st.rerun()
                with col4:
                    if st.button("📋", key=f"playlist_user_{song_id}", use_container_width=True):
                        open_add_to_playlist(song_id)
                st.divider()
        else:
            st.info("You haven't played any songs yet")

        if st.session_state.get("playlist_add_target"):
            render_add_to_playlist_panel(c, conn)

    with tab3:
        st.subheader("📊 Your Statistics")
        total_plays = c.execute("""
            SELECT COUNT(*) FROM play_history WHERE user_id=?
        """, (user_id,)).fetchone()[0]
        unique_songs = c.execute("""
            SELECT COUNT(DISTINCT song_id) FROM play_history WHERE user_id=?
        """, (user_id,)).fetchone()[0]
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f"""
            <div class="stat-card">
                <div style="font-size: 2em; margin-bottom: 10px;">▶️</div>
                <div class="metric-value">{total_plays}</div>
                <div class="metric-label">Total Plays</div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            <div class="stat-card">
                <div style="font-size: 2em; margin-bottom: 10px;">🎵</div>
                <div class="metric-value">{unique_songs}</div>
                <div class="metric-label">Unique Songs</div>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            avg_plays = total_plays // unique_songs if unique_songs > 0 else 0
            st.markdown(f"""
            <div class="stat-card">
                <div style="font-size: 2em; margin-bottom: 10px;">📊</div>
                <div class="metric-value">{avg_plays}</div>
                <div class="metric-label">Avg Plays/Song</div>
            </div>
            """, unsafe_allow_html=True)


def page_home(c, conn):
    st.markdown('<h1 class="page-title">🎵 Music Library</h1>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        search = st.text_input("🔍 Search songs, artists...", placeholder="Type to search")
    st.markdown("---")
    songs = c.execute("SELECT * FROM songs").fetchall()
    filtered_songs = [s for s in songs if not search or search.lower() in s[1].lower() or search.lower() in s[2].lower()]
    if filtered_songs:
        st.subheader(f"🎵 Found {len(filtered_songs)} songs")
        for s in filtered_songs:
            render_song_card(s, c, conn)
    else:
        st.info("📭 No songs found. Try a different search!")


def page_trending(c, conn):
    st.markdown('<h1 class="page-title">🔥 Trending Now</h1>', unsafe_allow_html=True)
    st.markdown("---")
    songs = c.execute("SELECT * FROM songs ORDER BY plays DESC LIMIT 10").fetchall()
    if songs:
        st.subheader("🏆 Top 10 Most Played")
        for idx, s in enumerate(songs, 1):
            col1, col2 = st.columns([0.5, 9.5])
            with col1:
                if idx <= 3:
                    medal = '🥇' if idx == 1 else '🥈' if idx == 2 else '🥉'
                    st.markdown(f"<h2 style='color: #FF9500; margin: 0;'>{medal}</h2>", unsafe_allow_html=True)
                else:
                    st.markdown(f"<h3 style='margin: 0;'>#{idx}</h3>", unsafe_allow_html=True)
            with col2:
                st.markdown(f"""
                <div class="song-item">
                    <h4 style="margin: 0 0 5px 0;">{s[1]}</h4>
                    <p style="color: rgba(255,255,255,0.7); margin: 0; font-size: 0.9em;">{s[2]}</p>
                    <small style="color: rgba(255,255,255,0.5);">▶️ {s[7]:,} plays | ❤️ {s[8]} likes</small>
                </div>
                """, unsafe_allow_html=True)
            render_song_card(s, c, conn)
    else:
        st.info("No songs yet!")


def page_liked_songs(c, conn):
    st.markdown('<h1 class="page-title">❤️ Your Liked Songs</h1>', unsafe_allow_html=True)
    st.markdown("---")
    songs = c.execute("""
        SELECT songs.* FROM songs
        JOIN likes ON songs.id = likes.song_id
        WHERE likes.user_id=?
        ORDER BY likes.id DESC
    """, (st.session_state.user_id,)).fetchall()
    if songs:
        st.subheader(f"❤️ {len(songs)} Liked Songs")
        for s in songs:
            render_song_card(s, c, conn)
    else:
        st.info("💔 You haven't liked any songs yet. Start liking!")


def page_playlists(c, conn):
    st.markdown('<h1 class="page-title">🎶 My Playlists</h1>', unsafe_allow_html=True)
    st.markdown("---")
    col1, col2 = st.columns([3, 1])
    with col1:
        name = st.text_input("📝 Create New Playlist", placeholder="Playlist name...")
    with col2:
        if st.button("✨ Create", use_container_width=True):
            if name:
                c.execute("INSERT INTO playlists (user_id, name, cover_image, created_at) VALUES (?, ?, ?, ?)",
                          (st.session_state.user_id, name, "", dt.now().strftime("%Y-%m-%d %H:%M:%S")))
                conn.commit()
                st.success("✅ Playlist created!")
                st.rerun()
            else:
                st.error("Please enter a playlist name")
    st.markdown("---")
    playlists = c.execute(
        "SELECT * FROM playlists WHERE user_id=? ORDER BY created_at DESC",
        (st.session_state.user_id,)
    ).fetchall()
    if playlists:
        st.subheader(f"📁 {len(playlists)} Playlists")
        for p in playlists:
            songs_in_playlist = c.execute("""
                SELECT COUNT(*) FROM playlist_songs WHERE playlist_id=?
            """, (p[0],)).fetchone()[0]
            with st.expander(f"🎶 {p[2]} ({songs_in_playlist} songs)", expanded=False):
                st.caption(f"📅 Created: {p[4][:10]}")
                st.markdown("---")
                songs = c.execute("""
                    SELECT songs.* FROM songs
                    JOIN playlist_songs ON songs.id = playlist_songs.song_id
                    WHERE playlist_songs.playlist_id=?
                """, (p[0],)).fetchall()
                if songs:
                    for idx, s in enumerate(songs, 1):
                        col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                        with col1:
                            st.markdown(f"**{idx}. {s[1]}** - {s[2]}")
                        with col2:
                            if st.button("▶️", key=f"play_pl_{p[0]}_{s[0]}", use_container_width=True):
                                log_play(st.session_state.user_id, s[0])
                                st.rerun()
                        with col3:
                            if st.button("❤️", key=f"like_pl_{p[0]}_{s[0]}", use_container_width=True):
                                toggle_like(c, conn, st.session_state.user_id, s[0])
                                st.rerun()
                        with col4:
                            if st.button("🗑️", key=f"remove_pl_{p[0]}_{s[0]}", use_container_width=True):
                                c.execute("DELETE FROM playlist_songs WHERE playlist_id=? AND song_id=?", (p[0], s[0]))
                                conn.commit()
                                st.rerun()
                else:
                    st.info("This playlist is empty")
                st.markdown("---")
                if st.button("🗑️ Delete Playlist", key=f"del_pl_{p[0]}", use_container_width=True):
                    c.execute("DELETE FROM playlist_songs WHERE playlist_id=?", (p[0],))
                    c.execute("DELETE FROM playlists WHERE id=?", (p[0],))
                    conn.commit()
                    st.success("Playlist deleted!")
                    st.rerun()
    else:
        st.info("📭 No playlists yet. Create one!")


def page_artists(c, conn):
    st.title("🎤 Artists")

    artists_list = c.execute("""
        SELECT DISTINCT artist FROM songs ORDER BY artist
    """).fetchall()
    if artists_list:
        st.subheader("🔥 Top Artists")
        top_artists = get_top_artists(limit=10)
        if top_artists:
            cols = st.columns(2)
            for idx, artist_data in enumerate(top_artists):
                artist_name, song_count, total_plays, total_likes = artist_data
                with cols[idx % 2]:
                    st.markdown(f"### 🎤 {artist_name}")
                    st.metric("Songs", song_count)
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Plays", total_plays or 0)
                    col2.metric("Likes", total_likes or 0)
                    if st.button("View Profile", key=f"artist_profile_{artist_name}"):
                        st.session_state.selected_artist = artist_name
                        st.rerun()
                    st.divider()
        if "selected_artist" in st.session_state and st.session_state.selected_artist:
            artist_name = st.session_state.selected_artist
            st.markdown("---")
            st.title(f"🎤 {artist_name}")
            if st.button("⬅️ Back to Artists"):
                st.session_state.selected_artist = None
                st.rerun()
            stats = get_artist_stats(artist_name)
            followers = get_artist_followers(artist_name)
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("🎵 Songs", stats['total_songs'])
            col2.metric("▶️ Total Plays", stats['total_plays'])
            col3.metric("❤️ Total Likes", stats['total_likes'])
            col4.metric("👥 Followers", followers)
            if st.session_state.user_id:
                if is_artist_followed(st.session_state.user_id, artist_name):
                    if st.button("➖ Unfollow Artist", key=f"unfollow_artist_{artist_name}"):
                        toggle_artist_follow(st.session_state.user_id, artist_name)
                        st.success("Unfollowed!")
                        st.rerun()
                else:
                    if st.button("➕ Follow Artist", key=f"follow_artist_{artist_name}"):
                        toggle_artist_follow(st.session_state.user_id, artist_name)
                        st.success("Following!")
                        st.rerun()
            st.markdown("---")
            st.subheader("🏆 Top Songs")
            top_songs = get_artist_top_songs(artist_name, limit=5)
            if top_songs:
                for idx, song in enumerate(top_songs, 1):
                    song_id, title, plays, likes, cover_path = song
                    col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                    with col1:
                        st.markdown(f"**{idx}. {title}**")
                        st.caption(f"▶️ {plays} plays | ❤️ {likes} likes")
                    with col2:
                        if st.button("▶️", key=f"play_artist_top_{song_id}"):
                            log_play(st.session_state.user_id, song_id)
                            st.rerun()
                    with col3:
                        if st.button("❤️", key=f"like_artist_top_{song_id}"):
                            toggle_like(c, conn, st.session_state.user_id, song_id)
                            st.rerun()
                    with col4:
                        if st.button("➕", key=f"add_playlist_artist_{song_id}"):
                            open_add_to_playlist(song_id)
                    st.divider()
            st.markdown("---")
            if st.session_state.get("playlist_add_target"):
                render_add_to_playlist_panel(c, conn)
            st.subheader("🎵 All Songs")
            all_songs = get_artist_songs(artist_name)
            if all_songs:
                st.caption(f"Total: {len(all_songs)} songs")
                for idx, song in enumerate(all_songs, 1):
                    song_id, title, artist_name_display, cover_path, plays, likes, uploaded = song
                    col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                    with col1:
                        st.markdown(f"**{idx}. {title}**")
                        st.caption(f"▶️ {plays} | ❤️ {likes} | 📅 {uploaded[:10]}")
                    with col2:
                        if st.button("▶️", key=f"play_artist_all_{song_id}"):
                            log_play(st.session_state.user_id, song_id)
                            st.rerun()
                    with col3:
                        if st.button("❤️", key=f"like_artist_all_{song_id}"):
                            toggle_like(c, conn, st.session_state.user_id, song_id)
                            st.rerun()
                    with col4:
                        if st.button("➕", key=f"add_artist_all_{song_id}"):
                            open_add_to_playlist(song_id)
                    st.divider()
    else:
        st.info("No artists found")


def page_music_videos(c, conn):
    st.markdown('<h1 class="page-title">🎬 Music Videos</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    from ui_components import render_video_card
    
    videos = get_videos()
    
    if videos:
        st.subheader(f"🎬 Total Videos: {len(videos)}")
        
        for v in videos:
            render_video_card(v)
    else:
        st.info("📭 No music videos available yet. Check back later!")


PAGE_HANDLERS = {
    "Logout": page_logout,
    "Register": page_register,
    "Login": page_login,
    "Dashboard": page_dashboard,
    "Add Song": page_add_song,
    "Add Video": page_add_video,
    "Manage Songs": page_manage_songs,
    "Manage Videos": page_manage_videos,
    "Users": page_users,
    "Profile": page_profile,
    "Home": page_home,
    "Trending": page_trending,
    "Liked Songs": page_liked_songs,
    "Playlists": page_playlists,
    "Artists": page_artists,
    "Music Videos": page_music_videos,
}
