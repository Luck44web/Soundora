import sqlite3
import streamlit as st

# =========================
# DATABASE CONNECTION
# =========================
def get_db():
    conn = sqlite3.connect("music.db", check_same_thread=False)
    c = conn.cursor()
    return conn, c


# =========================
# GET ARTIST ID
# =========================
def get_artist_id(c, artist_name):
    row = c.execute(
        "SELECT id FROM users WHERE username=?",
        (artist_name,)
    ).fetchone()

    return row[0] if row else None


# =========================
# CHECK IF FOLLOWING
# =========================
def is_following(c, follower_id, following_id):
    return c.execute("""
        SELECT 1 FROM follows 
        WHERE follower_id=? AND following_id=?
    """, (follower_id, following_id)).fetchone()


# =========================
# TOGGLE FOLLOW SYSTEM
# =========================
def toggle_follow(c, conn, follower_id, following_id):

    # validation
    if follower_id is None or following_id is None:
        st.error("Invalid user or artist ID")
        return

    if int(follower_id) == int(following_id):
        st.warning("You cannot follow yourself")
        return

    if is_following(c, follower_id, following_id):
        # UNFOLLOW
        c.execute("""
            DELETE FROM follows 
            WHERE follower_id=? AND following_id=?
        """, (follower_id, following_id))
        st.success("Unfollowed")
    else:
        # FOLLOW
        c.execute("""
            INSERT INTO follows (follower_id, following_id)
            VALUES (?, ?)
        """, (follower_id, following_id))
        st.success("Followed")

    conn.commit()


# =========================
# GET FOLLOW STATUS
# =========================
def get_follow_label(c, user_id, artist_id):
    if is_following(c, user_id, artist_id):
        return "Unfollow"
    return "Follow"


# =========================
# STREAMLIT BUTTON UI
# =========================
def follow_button_ui(user_id, artist_name):

    conn, c = get_db()

    # get artist id
    artist_id = get_artist_id(c, artist_name)

    if artist_id is None:
        st.error("Artist not found in database")
        return

    # button label
    label = get_follow_label(c, user_id, artist_id)

    # button
    if st.button(label, key=f"follow_{artist_id}"):

        toggle_follow(c, conn, user_id, artist_id)

        # IMPORTANT: refresh UI
        st.rerun()