import sqlite3
from datetime import datetime
import streamlit as st

# Get database connection
conn = sqlite3.connect("music.db", check_same_thread=False)
c = conn.cursor()

# =========================
# ▶️ PLAY HISTORY TRACKING
# =========================
def log_play(user_id, song_id):
    """Record when a user plays a song"""
    c.execute("""
        INSERT INTO play_history (user_id, song_id, played_at)
        VALUES (?, ?, ?)
    """, (user_id, song_id, str(datetime.now())))
    
    # Update play count on the song
    c.execute("""
        UPDATE songs SET plays = plays + 1 WHERE id = ?
    """, (song_id,))
    
    conn.commit()

def get_user_play_history(user_id, limit=20):
    """Get user's play history"""
    return c.execute("""
        SELECT s.id, s.title, s.artist, s.cover_path, ph.played_at
        FROM play_history ph
        JOIN songs s ON ph.song_id = s.id
        WHERE ph.user_id = ?
        ORDER BY ph.played_at DESC
        LIMIT ?
    """, (user_id, limit)).fetchall()

def get_most_played_songs(limit=10):
    """Get most played songs globally"""
    return c.execute("""
        SELECT id, title, artist, cover_path, plays, likes_count
        FROM songs
        ORDER BY plays DESC
        LIMIT ?
    """, (limit,)).fetchall()

def get_user_most_played_songs(user_id, limit=10):
    """Get user's most played songs"""
    return c.execute("""
        SELECT s.id, s.title, s.artist, s.cover_path, COUNT(*) as play_count
        FROM play_history ph
        JOIN songs s ON ph.song_id = s.id
        WHERE ph.user_id = ?
        GROUP BY s.id
        ORDER BY play_count DESC
        LIMIT ?
    """, (user_id, limit)).fetchall()

def get_now_playing(user_id):
    """Get the last song user played (now playing)"""
    result = c.execute("""
        SELECT s.id, s.title, s.artist, s.file_path, s.cover_path, s.lyrics, ph.played_at
        FROM play_history ph
        JOIN songs s ON ph.song_id = s.id
        WHERE ph.user_id = ?
        ORDER BY ph.played_at DESC
        LIMIT 1
    """, (user_id,)).fetchone()
    return result
