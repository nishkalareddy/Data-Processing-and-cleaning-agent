import psycopg2
from psycopg2 import OperationalError

def test_connection():
    try:
        connection = psycopg2.connect(
            dbname="demo",
            user="postgres",
            password="",
            host="localhost",
            port="5432"
        )

        cursor = connection.cursor()
        cursor.execute("SELECT * from user;")
        db_version = cursor.fetchone()
        print("Connected to PostgreSQL!")
        print("Database version:", db_version)

        cursor.close()
        connection.close()

    except OperationalError as e:
        print("Error connecting to PostgreSQL:", e)

test_connection()
