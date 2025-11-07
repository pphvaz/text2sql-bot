import sqlite3
import os

def setup_database():
    """Initialize the SQLite database with the demo schema"""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER
        )
    ''')
    
    # Create orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            product TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Insert sample data
    cursor.execute('DELETE FROM users')
    cursor.execute('DELETE FROM orders')
    
    users_data = [
        ('Pedro', 28),
        ('Ana', 32),
        ('Carlos', 40)
    ]
    
    cursor.executemany('INSERT INTO users (name, age) VALUES (?, ?)', users_data)
    
    orders_data = [
        (1, 'Livro'),
        (1, 'Notebook'),
        (2, 'Celular'),
        (3, 'Cadeira')
    ]
    
    cursor.executemany('INSERT INTO orders (user_id, product) VALUES (?, ?)', orders_data)
    
    conn.commit()
    conn.close()
    print("Database initialized successfully!")

if __name__ == "__main__":
    setup_database()
