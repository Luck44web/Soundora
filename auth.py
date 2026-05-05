import bcrypt
import sqlite3

# =========================
# PASSWORD
# =========================
def hash_pw(pw):
    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()

def check_pw(pw, hashed):
    return bcrypt.checkpw(pw.encode(), hashed.encode())

def create_admin_user(c, conn):
    # =========================
    # AUTO ADMIN
    # =========================
    admin_exists = c.execute(
        "SELECT 1 FROM users WHERE username=?",
        ("admin",)
    ).fetchone()

    if not admin_exists:
        c.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            ("admin", hash_pw("admin123"), "admin")
        )
        conn.commit()