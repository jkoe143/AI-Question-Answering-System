import sys
sys.dont_write_bytecode = True

from user_manager import signup, login, get_all_users, update_user, delete_user
from document_manager import upload_doc, delete_document, get_documents, load_on_startup
from query_manager import submit_query, get_query_logs
from openai import OpenAI

with open('../secret/gemini_key.txt', 'r') as f:
    gemini_key = f.read().strip()

client = OpenAI(api_key=gemini_key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")

def ask_ai(query, context):
    prompt = f"Context:\n{context}\n\nQuestion: {query}\n\nAnswer based only on the context above."
    response = client.chat.completions.create(
        model="gemini-2.0-flash",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

def admin_menu(user):
    while True:
        print("\n1. View users\n2. Edit user\n3. Delete user\n4. Logout")
        choice = input("Choice: ").strip()
        
        if choice == "1":
            users = get_all_users()
            for u in users:
                print(f"ID: {u[0]}, User: {u[1]}, Email: {u[2]}, Roles: {u[3]}")
        elif choice == "2":
            uid = int(input("User ID: "))
            uname = input("New username (enter to skip): ").strip() or None
            email = input("New email (enter to skip): ").strip() or None
            update_user(uid, uname, email)
        elif choice == "3":
            uid = int(input("User ID: "))
            delete_user(uid)
        elif choice == "4":
            break

def curator_menu(user):
    while True:
        print("\n1. Upload doc\n2. View my docs\n3. Delete doc\n4. Logout")
        choice = input("Choice: ").strip()
        
        if choice == "1":
            title = input("Title: ").strip()
            path = input("Filepath: ").strip()
            upload_doc(title, path, user['id'])
        elif choice == "2":
            docs = get_documents()
            for d in docs:
                if d[2] == user['username']:
                    print(f"ID: {d[0]}, Title: {d[1]}, Added: {d[3]}")
        elif choice == "3":
            doc_id = int(input("Doc ID: "))
            delete_document(doc_id, user['id'])
        elif choice == "4":
            break

def enduser_menu(user):
    while True:
        print("\n1. Query\n2. History\n3. Logout")
        choice = input("Choice: ").strip()
        
        if choice == "1":
            query = input("Query: ").strip()
            results = submit_query(user['id'], query)
            if results:
                for r in results:
                    print(f"\nRank {r['rank']}, Score: {r['score']:.3f}, Doc: {r['doc_id']}")
                    print(r['chunk'])
                
                if input("Use AI? (y/n): ").lower() == 'y':
                    context = "\n".join([r['chunk'] for r in results])
                    print("\nAI Answer:", ask_ai(query, context))
        elif choice == "2":
            logs = get_query_logs(user['id'])
            for log in logs:
                print(f"ID: {log[0]}, Query: {log[1]}, Time: {log[2]}")
        elif choice == "3":
            break

def main():
    print("~~~ Question Answering System ~~~")
    load_on_startup()
    
    while True:
        print("\n1. Signup\n2. Login\n3. Exit")
        choice = input("Choice: ").strip()
        
        if choice == "1":
            uname = input("Username: ").strip()
            email = input("Email: ").strip()
            pw = input("Password: ").strip()
            role = input("Role (Admin/Curator/EndUser): ").strip()
            signup(uname, email, pw, role)
        elif choice == "2":
            uname = input("Username: ").strip()
            pw = input("Password: ").strip()
            user = login(uname, pw)
            if user:
                if 'Admin' in user['roles']:
                    admin_menu(user)
                elif 'Curator' in user['roles']:
                    curator_menu(user)
                elif 'EndUser' in user['roles']:
                    enduser_menu(user)
        elif choice == "3":
            break

if __name__ == "__main__":
    main()