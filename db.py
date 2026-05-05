import sqlite3
import os

conn = None
c = None

# =========================
# DATABASE
# =========================
def init_db():
    global conn, c
    if conn is not None and c is not None:
        return conn, c

    conn = sqlite3.connect("music.db", check_same_thread=False)
    c = conn.cursor()

    # SONGS
    c.execute("""
    CREATE TABLE IF NOT EXISTS songs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        artist TEXT,
        file_path TEXT,
        cover_path TEXT,
        lyrics TEXT,
        uploaded_at TEXT,
        plays INTEGER DEFAULT 0,
        likes_count INTEGER DEFAULT 0
    )
    """)

    try:
        c.execute("ALTER TABLE songs ADD COLUMN lyrics TEXT")
    except:
        pass

    # USERS
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT DEFAULT 'user',
        failed_attempts INTEGER DEFAULT 0,
        locked_until TEXT
    )
    """)

    # LIKES
    c.execute("""
    CREATE TABLE IF NOT EXISTS likes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        song_id INTEGER
    )
    """)

    # PLAYLISTS
    c.execute("""
    CREATE TABLE IF NOT EXISTS playlists (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        name TEXT,
        cover_image TEXT,
        created_at TEXT
    )
    """)

    try:
        c.execute("ALTER TABLE playlists ADD COLUMN cover_image TEXT")
    except:
        pass
    
    try:
        c.execute("ALTER TABLE playlists ADD COLUMN created_at TEXT")
    except:
        pass

    c.execute("""
    CREATE TABLE IF NOT EXISTS playlist_songs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        playlist_id INTEGER,
        song_id INTEGER
    )
    """)

    # 🔥 FOLLOW SYSTEM
    c.execute("""
    CREATE TABLE IF NOT EXISTS follows (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        follower_id INTEGER,
        following_id INTEGER
    )
    """)

    # ▶️ PLAY HISTORY
    c.execute("""
    CREATE TABLE IF NOT EXISTS play_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        song_id INTEGER,
        played_at TEXT
    )
    """)

    # 🎬 MUSIC VIDEOS
    c.execute("""
    CREATE TABLE IF NOT EXISTS music_videos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        artist TEXT,
        video_path TEXT,
        thumbnail_path TEXT,
        description TEXT,
        uploaded_at TEXT,
        views INTEGER DEFAULT 0,
        likes_count INTEGER DEFAULT 0
    )
    """)

    conn.commit()
    
    os.makedirs("songs", exist_ok=True)
    os.makedirs("covers", exist_ok=True)
    os.makedirs("videos", exist_ok=True)
    os.makedirs("thumbnails", exist_ok=True)
    
    return conn, c


def get_db():
    global conn, c
    if conn is None or c is None:
        init_db()
    return conn, c