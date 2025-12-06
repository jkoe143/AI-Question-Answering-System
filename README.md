# AI Question Answering System

A document question-answering system using vector search and AI to retrieve and generate answers from text documents.

## Features

- Vector-based semantic search with FAISS
- AI-enhanced answers using Google Gemini API
- Role-based access control (Admin, Curator, EndUser)
- PostgreSQL database for users, documents, and query logs
- Web interface (Flask) and CLI application

## Tech Stack

Python • Flask • PostgreSQL • FAISS • SentenceTransformers • Bootstrap 5

## Setup

### Database Setup

1. **Install PostgreSQL** (if not already installed):

   - Download from https://postgresql.org/download/
   - During installation, set a password for the postgres user

2. **Create the database**:

   Open **SQL Shell (psql)** and use default values for all prompts, then enter your password and create the database:

```sql
   CREATE DATABASE cs480_project;
   \q
```

3. **Run the schema**:

   Navigate to the project directory in a terminal, then run:

```bash
   psql -U postgres -d cs480_project -f sql/createSchema.sql
```

_Note: You may need to use the full path to psql if it's not in your PATH._

4. **Add Gemini API key**:

```bash
   echo "your_api_key" > secret/gemini_key.txt
```

### Running the CLI Application

1. **Install dependencies**:

```bash
   pip install -r requirements.txt
```

2. **Start the CLI application**:

```bash
   cd src
   python app.py
```

3. **Enter your PostgreSQL password** when prompted on first run

4. **Use the system**:
   - **Signup** with a role (Admin/Curator/EndUser)
   - **Login** with your credentials
   - **Admin**: Manage users
   - **Curator**: Upload/delete documents
   - **EndUser**: Query documents with AI-enhanced answers

### Running the Web Application (Flask)

1. **Install dependencies** (if not already done):

```bash
   pip install -r requirements.txt
```

2. **Start the Flask web server**:

```bash
   cd src
   python web_app.py
```

3. **Open your web browser** and navigate to:

```
   http://localhost:5000
```

4. **Enter your PostgreSQL password** when prompted on first run

5. **Use the web interface**:
   - **Sign Up**: Create a new account with a role (Admin/Curator/EndUser)
   - **Login**: Sign in with your credentials
   - **Admin Dashboard**: View, edit, and delete users
   - **Curator Dashboard**: Upload and manage documents
   - **EndUser Dashboard**: Query documents and view AI-enhanced answers

### Note for Users

The database connection (`src/setup_db.py`) is configured for:

- **Database name**: `cs480_project` (must match)
- **User**: `postgres` (default PostgreSQL user)
- **Host**: `localhost`
- **Port**: `5432`

## Demo

[Watch Demo Video](https://drive.google.com/file/d/1X1V0U_f2uugUd7Wj5xnlW71yNp5U53js/view?usp=sharing)
