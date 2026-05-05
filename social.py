import db


def _db():
    return db.get_db()

# ================= LIKE =================
def is_liked(user_id, song_id):
    conn, c = _db()
    return c.execute(
        "SELECT 1 FROM likes WHERE user_id=? AND song_id=?",
        (user_id, song_id)
    ).fetchone()

def toggle_like(user_id, song_id):
    conn, c = _db()
    if is_liked(user_id, song_id):
        c.execute("DELETE FROM likes WHERE user_id=? AND song_id=?",
                  (user_id, song_id))
        c.execute("""
        UPDATE songs SET likes_count = CASE 
        WHEN likes_count > 0 THEN likes_count - 1 
        ELSE 0 END
        WHERE id=?
    """, (song_id,))
    else:
        c.execute("INSERT INTO likes VALUES (NULL, ?, ?)",
                  (user_id, song_id))
        c.execute("""
        UPDATE songs SET likes_count = likes_count + 1
        WHERE id=?
    """, (song_id,))
    conn.commit()
# ================= FOLLOW =================
def is_following(follower_id, following_id):
    conn, c = _db()
    return c.execute("""
        SELECT 1 FROM follows 
        WHERE follower_id=? AND following_id=?
    """, (follower_id, following_id)).fetchone()

def toggle_follow(follower_id, following_id):
    if follower_id == following_id:
        return

    conn, c = _db()
    if is_following(follower_id, following_id):
        c.execute("""
            DELETE FROM follows 
            WHERE follower_id=? AND following_id=?
        """, (follower_id, following_id))
    else:
        c.execute("""
            INSERT INTO follows (follower_id, following_id)
            VALUES (?, ?)
        """, (follower_id, following_id))

    conn.commit()