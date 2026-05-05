import streamlit as st

# =========================
# 🔗 LIKE SYSTEM
# =========================
def is_liked(c, user_id, song_id):
    return c.execute(
        "SELECT 1 FROM likes WHERE user_id=? AND song_id=?",
        (user_id, song_id)
    ).fetchone()

def toggle_like(c, conn, user_id, song_id):
    if is_liked(c, user_id, song_id):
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