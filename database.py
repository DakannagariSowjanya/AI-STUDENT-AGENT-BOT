import os

import psycopg2
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash

# Load variables from .env
load_dotenv()


# ==========================================================
# DATABASE CONNECTION
# ==========================================================

def get_db_connection():

    connection = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    return connection


# ==========================================================
# CREATE USER
# ==========================================================

def create_user(name, email, password):

    connection = get_db_connection()

    try:

        cursor = connection.cursor()

        password_hash = generate_password_hash(password)

        cursor.execute(
            """
            INSERT INTO users (name, email, password_hash)
            VALUES (%s, %s, %s)
            RETURNING id;
            """,
            (name, email, password_hash)
        )

        user_id = cursor.fetchone()[0]

        connection.commit()

        return user_id

    finally:

        cursor.close()
        connection.close()


# ==========================================================
# GET USER BY EMAIL
# ==========================================================

def get_user_by_email(email):

    connection = get_db_connection()

    try:

        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT id, name, email, password_hash
            FROM users
            WHERE email = %s;
            """,
            (email,)
        )

        user = cursor.fetchone()

        return user

    finally:

        cursor.close()
        connection.close()


# ==========================================================
# GET USER BY ID
# ==========================================================

def get_user_by_id(user_id):

    connection = get_db_connection()

    try:

        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT id, name, email
            FROM users
            WHERE id = %s;
            """,
            (user_id,)
        )

        user = cursor.fetchone()

        return user

    finally:

        cursor.close()
        connection.close()


# ==========================================================
# VERIFY PASSWORD
# ==========================================================

def verify_password(password, password_hash):

    return check_password_hash(
        password_hash,
        password
    )


# ==========================================================
# TEST DATABASE CONNECTION
# ==========================================================

if __name__ == "__main__":

    try:

        connection = get_db_connection()

        print("✅ PostgreSQL connected successfully!")

        connection.close()

    except Exception as e:

        print("❌ PostgreSQL connection failed:")

        print(e)