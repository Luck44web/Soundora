import sqlite3
from datetime import datetime
from PIL import Image, ImageDraw
import os

# Get database connection
conn = sqlite3.connect("music.db", check_same_thread=False)
c = conn.cursor()

# =========================
# 🎶 PLAYLIST MANAGEMENT
# =========================

def create_playlist(user_id, name, cover_image=None):
    """Create a new playlist"""
    c.execute("""
        INSERT INTO playlists (user_id, name, cover_image, created_at)
        VALUES (?, ?, ?, ?)
    """, (user_id, name, cover_image, str(datetime.now())))
    conn.commit()
    
    # Return the newly created playlist ID
    return c.lastrowid

def get_user_playlists(user_id):
    """Get all playlists for a user"""
    return c.execute("""
        SELECT id, name, cover_image, created_at
        FROM playlists
        WHERE user_id = ?
        ORDER BY created_at DESC
    """, (user_id,)).fetchall()

def get_playlist_songs(playlist_id):
    """Get all songs in a playlist"""
    return c.execute("""
        SELECT s.id, s.title, s.artist, s.cover_path, s.plays, s.likes_count
        FROM playlist_songs ps
        JOIN songs s ON ps.song_id = s.id
        WHERE ps.playlist_id = ?
    """, (playlist_id,)).fetchall()

def add_song_to_playlist(playlist_id, song_id):
    """Add a song to a playlist"""
    # Check if song already in playlist
    exists = c.execute("""
        SELECT 1 FROM playlist_songs
        WHERE playlist_id = ? AND song_id = ?
    """, (playlist_id, song_id)).fetchone()
    
    if not exists:
        c.execute("""
            INSERT INTO playlist_songs (playlist_id, song_id)
            VALUES (?, ?)
        """, (playlist_id, song_id))
        conn.commit()
        return True
    return False

def remove_song_from_playlist(playlist_id, song_id):
    """Remove a song from a playlist"""
    c.execute("""
        DELETE FROM playlist_songs
        WHERE playlist_id = ? AND song_id = ?
    """, (playlist_id, song_id))
    conn.commit()

def delete_playlist(playlist_id):
    """Delete a playlist and all its songs"""
    # Delete songs from playlist
    c.execute("DELETE FROM playlist_songs WHERE playlist_id = ?", (playlist_id,))
    
    # Delete playlist
    c.execute("DELETE FROM playlists WHERE id = ?", (playlist_id,))
    
    conn.commit()

def get_playlist_details(playlist_id):
    """Get playlist details"""
    return c.execute("""
        SELECT id, name, cover_image, created_at
        FROM playlists
        WHERE id = ?
    """, (playlist_id,)).fetchone()

def generate_playlist_cover(playlist_name, song_covers=None):
    """Generate a cover image for a playlist"""
    # Create a colorful grid cover
    colors = [
        (255, 107, 107),  # Red
        (255, 167, 38),   # Orange
        (255, 235, 59),   # Yellow
        (76, 175, 80),    # Green
        (33, 150, 243),   # Blue
        (156, 39, 176),   # Purple
    ]
    
    # Create image
    img_size = 300
    img = Image.new('RGB', (img_size, img_size), color=(40, 40, 40))
    draw = ImageDraw.Draw(img)
    
    # Draw colorful grid sections with song covers or colors
    section_size = img_size // 2
    color_idx = 0
    
    for i in range(2):
        for j in range(2):
            x = j * section_size
            y = i * section_size
            color = colors[color_idx % len(colors)]
            draw.rectangle([x, y, x + section_size, y + section_size], fill=color)
            color_idx += 1
    
    # Save the cover image
    os.makedirs("playlist_covers", exist_ok=True)
    cover_path = f"playlist_covers/playlist_{playlist_name.replace(' ', '_')}_{datetime.now().timestamp()}.png"
    img.save(cover_path)
    
    return cover_path

def update_playlist_cover(playlist_id, cover_path):
    """Update playlist cover image"""
    c.execute("""
        UPDATE playlists
        SET cover_image = ?
        WHERE id = ?
    """, (cover_path, playlist_id))
    conn.commit()

def get_playlist_song_count(playlist_id):
    """Get number of songs in a playlist"""
    return c.execute("""
        SELECT COUNT(*) FROM playlist_songs WHERE playlist_id = ?
    """, (playlist_id,)).fetchone()[0]
