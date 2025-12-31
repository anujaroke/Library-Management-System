import mysql.connector
from app.core.config import settings
import os

def init_db():
    print(f"Connecting to {settings.DB_HOST}...")
    try:
        conn = mysql.connector.connect(
            host=settings.DB_HOST,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD
        )
        cursor = conn.cursor()
        
        # Create DB if not exists
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {settings.DB_NAME}")
        cursor.execute(f"USE {settings.DB_NAME}")
        
        # Read schema.sql
        print("Reading schema.sql...")
        if not os.path.exists("schema.sql"):
            print("schema.sql not found!")
            return

        with open("schema.sql", "r") as f:
            schema = f.read()
        
        # Execute schema
        # Simple split by ;
        print("Executing schema...")
        commands = schema.split(';')
        for command in commands:
            command = command.strip()
            if command:
                try:
                    cursor.execute(command)
                except Exception as e:
                    print(f"Error executing command: {command[:50]}... -> {e}")
        
        # Seed category
        print("Seeding category...")
        try:
            cursor.execute("SELECT id FROM categories WHERE name = 'Fiction'")
            if not cursor.fetchone():
                cursor.execute("INSERT INTO categories (name) VALUES ('Fiction')")
                print("Category 'Fiction' added.")
            else:
                print("Category 'Fiction' already exists.")
        except Exception as e:
            print(f"Error seeding category: {e}")

        conn.commit()
        conn.close()
        print("Database initialized and seeded successfully.")
    except Exception as e:
        print(f"Error initializing database: {e}")

if __name__ == "__main__":
    init_db()
