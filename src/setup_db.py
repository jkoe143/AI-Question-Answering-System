import psycopg2
import getpass
import os

user_password = None

def connect_db():
    global user_password
    if user_password is None:
        user_password = getpass.getpass("Enter your PostgreSQL password: ")
    
    return psycopg2.connect(
        dbname='cs480_project',
        user='postgres',
        password=user_password,
        host='localhost',
        port=5432
    )
    
    