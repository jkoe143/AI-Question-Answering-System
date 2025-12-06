import hashlib
from setup_db import connect_db

def hash_pw(password):
    return hashlib.sha256(password.encode()).hexdigest()

def signup(username, email, password, role):
    conn = connect_db()
    cur = conn.cursor()
    try:
        hashed_pw = hash_pw(password)
        cur.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s) RETURNING id",
                   (username, email, hashed_pw))
        user_id = cur.fetchone()[0]
        
        cur.execute("SELECT id FROM roles WHERE name = %s", (role,))
        role_id = cur.fetchone()[0]
        
        cur.execute("INSERT INTO user_roles (user_id, role_id) VALUES (%s, %s)", (user_id, role_id))
        conn.commit()
        print(f"User {username} registered as {role}")
    except Exception as e:
        conn.rollback()
        print(f"User signup error: {e}")
        raise  # Re-raise exception for Flask to handle
    finally:
        cur.close()
        conn.close()

def login(username, password):
    conn = connect_db()
    cur = conn.cursor()
    try:
        hashed = hash_pw(password)
        cur.execute("SELECT id, username, email FROM users WHERE username = %s AND password = %s",
                   (username, hashed))
        user = cur.fetchone()
        if not user:
            print("Invalid login")
            return None
        
        cur.execute("""SELECT r.name FROM roles r JOIN user_roles ur ON r.id = ur.role_id 
                      WHERE ur.user_id = %s""", (user[0],))
        roles = [row[0] for row in cur.fetchall()]
        
        return {'id': user[0], 'username': user[1], 'email': user[2], 'roles': roles}
    finally:
        cur.close()
        conn.close()

def get_all_users():
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""SELECT u.id, u.username, u.email, array_agg(r.name) as roles
                      FROM users u
                      LEFT JOIN user_roles ur ON u.id = ur.user_id
                      LEFT JOIN roles r ON ur.role_id = r.id
                      GROUP BY u.id ORDER BY u.id""")
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

def delete_user(user_id):
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("SELECT COUNT(*) FROM documents WHERE added_by = %s", (user_id,))
        doc_count = cur.fetchone()[0]
        
        if doc_count > 0:
            print(f"User cannot be deleted: they have {doc_count} document(s) in the system")
            print("Please delete their documents first")
            return
        
        cur.execute("DELETE FROM users WHERE id = %s", (user_id,))
        conn.commit()
        print("User deleted")
    except Exception as e:
        conn.rollback()
        print(f"User delete error: {e}")
        raise  # Re-raise exception for Flask to handle
    finally:
        cur.close()
        conn.close()
        
def update_user(user_id, new_username=None, new_email=None):
    conn = connect_db()
    cur = conn.cursor()
    try:
        if new_username:
            cur.execute("UPDATE users SET username = %s WHERE id = %s", (new_username, user_id))
        if new_email:
            cur.execute("UPDATE users SET email = %s WHERE id = %s", (new_email, user_id))
        conn.commit()
        print("User updated")
    except Exception as e:
        conn.rollback()
        print(f"User update error: {e}")
        raise  # Re-raise exception for Flask to handle
    finally:
        cur.close()
        conn.close()

