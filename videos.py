import os
import uuid
import datetime
import streamlit as st
import base64
import db
# Create directories
os.makedirs("videos", exist_ok=True)
os.makedirs("thumbnails", exist_ok=True)


def _db():
    return db.get_db()

def upload_video(title, artist, description, video_file, thumbnail):
    """Upload video and return file paths"""
    # Save video file
    video_path = os.path.join("videos", f"{uuid.uuid4()}_{video_file.name}")
    with open(video_path, "wb") as f:
        f.write(video_file.read())

    # Save thumbnail image (optional)
    thumbnail_path = ""
    if thumbnail:
        thumbnail_path = os.path.join("thumbnails", f"{uuid.uuid4()}_{thumbnail.name}")
        with open(thumbnail_path, "wb") as f:
            f.write(thumbnail.read())

    # Insert into database
    conn, c = _db()
    c.execute("""
        INSERT INTO music_videos (title, artist, video_path, thumbnail_path, description, uploaded_at, views, likes_count)
        VALUES (?,?,?,?,?,?,0,0)
    """, (title, artist, video_path, thumbnail_path, description, str(datetime.datetime.now())))
    
    conn.commit()
    
    return video_path, thumbnail_path

def get_videos():
    """Get all videos"""
    conn, c = _db()
    return c.execute("SELECT * FROM music_videos ORDER BY uploaded_at DESC").fetchall()

def get_videos_by_artist(artist):
    """Get videos by artist"""
    conn, c = _db()
    return c.execute("SELECT * FROM music_videos WHERE artist=? ORDER BY uploaded_at DESC", (artist,)).fetchall()

def trending_videos():
    """Get top 10 trending videos"""
    conn, c = _db()
    return c.execute(
        "SELECT * FROM music_videos ORDER BY views DESC LIMIT 10"
    ).fetchall()

def most_liked_videos():
    """Get top 10 most liked videos"""
    conn, c = _db()
    return c.execute(
        "SELECT * FROM music_videos ORDER BY likes_count DESC LIMIT 10"
    ).fetchall()

def increment_video_views(video_id):
    """Increment video view count"""
    conn, c = _db()
    c.execute("UPDATE music_videos SET views = views + 1 WHERE id = ?", (video_id,))
    conn.commit()

def like_video(video_id):
    """Increment video like count"""
    conn, c = _db()
    c.execute("UPDATE music_videos SET likes_count = likes_count + 1 WHERE id = ?", (video_id,))
    conn.commit()

def delete_video(video_id):
    """Delete a video and its files"""
    try:
        conn, c = _db()
        video = c.execute("SELECT video_path, thumbnail_path FROM music_videos WHERE id = ?", (video_id,)).fetchone()
        if video:
            # Delete files
            if video[0] and os.path.exists(video[0]):
                os.remove(video[0])
            if video[1] and os.path.exists(video[1]):
                os.remove(video[1])
            
            # Delete from database
            c.execute("DELETE FROM music_videos WHERE id = ?", (video_id,))
            conn.commit()
            return True
    except Exception as e:
        print(f"Error deleting video: {e}")
        return False
