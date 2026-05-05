import sqlite3
from datetime import datetime

# Get database connection
conn = sqlite3.connect("music.db", check_same_thread=False)
c = conn.cursor()

# =========================
# 🎤 ARTIST PROFILE SYSTEM
# =========================

def get_artist_songs(artist_name):
    """Get all songs by an artist"""
    return c.execute("""
        SELECT id, title, artist, cover_path, plays, likes_count, uploaded_at
        FROM songs
        WHERE artist = ?
        ORDER BY plays DESC
    """, (artist_name,)).fetchall()

def get_artist_stats(artist_name):
    """Get artist statistics"""
    stats = c.execute("""
        SELECT 
            COUNT(DISTINCT id) as total_songs,
            SUM(plays) as total_plays,
            SUM(likes_count) as total_likes
        FROM songs
        WHERE artist = ?
    """, (artist_name,)).fetchone()
    
    return {
        'total_songs': stats[0] or 0,
        'total_plays': stats[1] or 0,
        'total_likes': stats[2] or 0
    }

def get_artist_followers(artist_name):
    """Get number of followers for an artist"""
    return c.execute("""
        SELECT COUNT(DISTINCT follower_id)
        FROM follows
        WHERE following_id IN (
            SELECT id FROM users WHERE username = ?
        )
    """, (artist_name,)).fetchone()[0] or 0

def is_artist_followed(user_id, artist_name):
    """Check if user follows an artist"""
    artist = c.execute("SELECT id FROM users WHERE username = ?", (artist_name,)).fetchone()
    if artist:
        return c.execute("""
            SELECT 1 FROM follows
            WHERE follower_id = ? AND following_id = ?
        """, (user_id, artist[0])).fetchone()
    return False

def toggle_artist_follow(user_id, artist_name):
    """Toggle follow status for an artist"""
    artist = c.execute("SELECT id FROM users WHERE username = ?", (artist_name,)).fetchone()
    if not artist:
        return False
    
    artist_id = artist[0]
    
    if is_artist_followed(user_id, artist_name):
        c.execute("""
            DELETE FROM follows
            WHERE follower_id = ? AND following_id = ?
        """, (user_id, artist_id))
    else:
        c.execute("""
            INSERT INTO follows (follower_id, following_id)
            VALUES (?, ?)
        """, (user_id, artist_id))
    
    conn.commit()
    return True

def get_top_artists(limit=10):
    """Get top artists by total plays"""
    return c.execute("""
        SELECT 
            artist,
            COUNT(id) as song_count,
            SUM(plays) as total_plays,
            SUM(likes_count) as total_likes
        FROM songs
        GROUP BY artist
        ORDER BY total_plays DESC
        LIMIT ?
    """, (limit,)).fetchall()

def get_artist_top_songs(artist_name, limit=5):
    """Get top 5 songs by an artist"""
    return c.execute("""
        SELECT id, title, plays, likes_count, cover_path
        FROM songs
        WHERE artist = ?
        ORDER BY plays DESC
        LIMIT ?
    """, (artist_name, limit)).fetchall()
