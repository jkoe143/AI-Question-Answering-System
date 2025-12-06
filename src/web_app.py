import sys
sys.dont_write_bytecode = True

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from functools import wraps
import os
from werkzeug.utils import secure_filename
from user_manager import signup, login, get_all_users, update_user, delete_user
from document_manager import upload_doc, delete_document, get_documents, load_on_startup
from query_manager import submit_query, get_query_logs
from openai import OpenAI

app = Flask(__name__)
app.secret_key = os.urandom(24)  # Secret key for sessions
app.config['UPLOAD_FOLDER'] = '../uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Load Gemini API key
with open('../secret/gemini_key.txt', 'r') as f:
    gemini_key = f.read().strip()

client = OpenAI(api_key=gemini_key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")

def ask_ai(query, context):
    """Generate AI answer based on context"""
    prompt = f"Context:\n{context}\n\nQuestion: {query}\n\nAnswer based only on the context above."
    response = client.chat.completions.create(
        model="gemini-2.0-flash",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page.', 'warning')
            return redirect(url_for('login_route'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(*roles):
    """Decorator to require specific role(s)"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please login to access this page.', 'warning')
                return redirect(url_for('login_route'))
            user_roles = session.get('roles', [])
            if not any(role in user_roles for role in roles):
                flash('You do not have permission to access this page.', 'danger')
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@app.route('/')
def index():
    """Home page"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup_route():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        role = request.form.get('role', '').strip()
        
        if not all([username, email, password, role]):
            flash('All fields are required.', 'danger')
            return render_template('signup.html')
        
        if role not in ['Admin', 'Curator', 'EndUser']:
            flash('Invalid role selected.', 'danger')
            return render_template('signup.html')
        
        try:
            signup(username, email, password, role)
            flash(f'Account created successfully! Please login.', 'success')
            return redirect(url_for('login_route'))
        except Exception as e:
            flash(f'Registration failed: {str(e)}', 'danger')
            return render_template('signup.html')
    
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login_route():
    """User login"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username or not password:
            flash('Username and password are required.', 'danger')
            return render_template('login.html')
        
        user = login(username, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['email'] = user['email']
            session['roles'] = user['roles']
            flash(f'Welcome back, {user["username"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
            return render_template('login.html')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login_route'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Role-based dashboard redirect"""
    roles = session.get('roles', [])
    if 'Admin' in roles:
        return redirect(url_for('admin_dashboard'))
    elif 'Curator' in roles:
        return redirect(url_for('curator_dashboard'))
    elif 'EndUser' in roles:
        return redirect(url_for('enduser_dashboard'))
    else:
        flash('No valid role assigned.', 'danger')
        return redirect(url_for('logout'))

# Admin Routes
@app.route('/admin/dashboard')
@login_required
@role_required('Admin')
def admin_dashboard():
    """Admin dashboard"""
    users = get_all_users()
    return render_template('admin/dashboard.html', users=users)

@app.route('/admin/users')
@login_required
@role_required('Admin')
def admin_users():
    """View all users"""
    users = get_all_users()
    return render_template('admin/users.html', users=users)

@app.route('/admin/users/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
@role_required('Admin')
def admin_edit_user(user_id):
    """Edit user"""
    if request.method == 'POST':
        new_username = request.form.get('username', '').strip() or None
        new_email = request.form.get('email', '').strip() or None
        
        try:
            update_user(user_id, new_username, new_email)
            flash('User updated successfully.', 'success')
            return redirect(url_for('admin_users'))
        except Exception as e:
            flash(f'Update failed: {str(e)}', 'danger')
    
    # Get user info for form
    users = get_all_users()
    user = next((u for u in users if u[0] == user_id), None)
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('admin_users'))
    
    return render_template('admin/edit_user.html', user=user)

@app.route('/admin/users/<int:user_id>/delete', methods=['POST'])
@login_required
@role_required('Admin')
def admin_delete_user(user_id):
    """Delete user"""
    try:
        delete_user(user_id)
        flash('User deleted successfully.', 'success')
    except Exception as e:
        flash(f'Delete failed: {str(e)}', 'danger')
    return redirect(url_for('admin_users'))

# Curator Routes
@app.route('/curator/dashboard')
@login_required
@role_required('Curator')
def curator_dashboard():
    """Curator dashboard"""
    all_docs = get_documents()
    my_docs = [doc for doc in all_docs if doc[2] == session['username']]
    return render_template('curator/dashboard.html', documents=my_docs)

@app.route('/curator/upload', methods=['GET', 'POST'])
@login_required
@role_required('Curator')
def curator_upload():
    """Upload document"""
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        file = request.files.get('file')
        
        if not title:
            flash('Title is required.', 'danger')
            return render_template('curator/upload.html')
        
        if not file or file.filename == '':
            flash('Please select a file.', 'danger')
            return render_template('curator/upload.html')
        
        # Validate file extension
        if not file.filename.endswith('.txt'):
            flash('Only .txt files are allowed.', 'danger')
            return render_template('curator/upload.html')
        
        # Save file temporarily
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            upload_doc(title, filepath, session['user_id'])
            # Clean up temp file
            if os.path.exists(filepath):
                os.remove(filepath)
            flash(f'Document "{title}" uploaded successfully!', 'success')
            return redirect(url_for('curator_documents'))
        except Exception as e:
            # Clean up temp file on error
            if os.path.exists(filepath):
                os.remove(filepath)
            flash(f'Upload failed: {str(e)}', 'danger')
            return render_template('curator/upload.html')
    
    return render_template('curator/upload.html')

@app.route('/curator/documents')
@login_required
@role_required('Curator')
def curator_documents():
    """View curator's documents"""
    all_docs = get_documents()
    my_docs = [doc for doc in all_docs if doc[2] == session['username']]
    return render_template('curator/documents.html', documents=my_docs)

@app.route('/curator/documents/<int:doc_id>/delete', methods=['POST'])
@login_required
@role_required('Curator')
def curator_delete_document(doc_id):
    """Delete document"""
    try:
        delete_document(doc_id, session['user_id'])
        flash('Document deleted successfully.', 'success')
    except Exception as e:
        flash(f'Delete failed: {str(e)}', 'danger')
    return redirect(url_for('curator_documents'))

# EndUser Routes
@app.route('/enduser/dashboard')
@login_required
@role_required('EndUser')
def enduser_dashboard():
    """EndUser dashboard"""
    return render_template('enduser/dashboard.html')

@app.route('/enduser/query', methods=['GET', 'POST'])
@login_required
@role_required('EndUser')
def enduser_query():
    """Submit query"""
    if request.method == 'POST':
        query_text = request.form.get('query', '').strip()
        use_ai = request.form.get('use_ai') == 'on'
        
        if not query_text:
            flash('Please enter a query.', 'danger')
            return render_template('enduser/query.html')
        
        try:
            results = submit_query(session['user_id'], query_text, k=3)
            
            if not results:
                flash('No results found. Please try a different query.', 'warning')
                return render_template('enduser/query.html')
            
            ai_answer = None
            if use_ai:
                context = "\n".join([r['chunk'] for r in results])
                ai_answer = ask_ai(query_text, context)
            
            return render_template('enduser/query.html', 
                                 query=query_text, 
                                 results=results, 
                                 ai_answer=ai_answer)
        except Exception as e:
            flash(f'Query failed: {str(e)}', 'danger')
            return render_template('enduser/query.html')
    
    return render_template('enduser/query.html')

@app.route('/enduser/history')
@login_required
@role_required('EndUser')
def enduser_history():
    """View query history"""
    logs = get_query_logs(session['user_id'])
    return render_template('enduser/history.html', logs=logs)

if __name__ == '__main__':
    # Load documents on startup - wrap in try-except to handle password prompt
    try:
        load_on_startup()
    except Exception as e:
        print(f"Warning: Could not load documents on startup: {e}")
        print("Documents will be loaded on first request.")
    
    app.run(debug=True, host='0.0.0.0', port=5000)

