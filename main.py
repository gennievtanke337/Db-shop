import sqlite3
from datetime import date


DB_NAME = "database.db"

def create_tables(cur):
    cur.execute('''
    CREATE TABLE IF NOT EXISTS products (
        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        price REAL NOT NULL
    )
    ''')
    cur.execute('''
    CREATE TABLE IF NOT EXISTS customers (
        customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE
    )
    ''')
    cur.execute('''
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        order_date DATE NOT NULL,
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
        FOREIGN KEY (product_id) REFERENCES products(product_id)
    )
    ''')


def insert_sample_data(cur):
    products = [
        ("iPhone 15", "смартфони", 1200),
        ("Samsung Galaxy S23", "смартфони", 1100),
        ("MacBook Air M2", "ноутбуки", 1600),
        ("Dell XPS 13", "ноутбуки", 1500),
        ("iPad Pro", "планшети", 900),
        ("Samsung Galaxy Tab", "планшети", 800)
    ]
    customers = [
        ("Олег", "Іваненко", "oleg@example.com"),
        ("Марія", "Петренко", "maria@example.com"),
        ("Андрій", "Сидоренко", "andriy@example.com")
    ]
    orders = [
        (1, 1, 2, str(date.today())),  
        (2, 3, 1, str(date.today())),  
        (3, 2, 1, str(date.today())),  
        (1, 4, 1, str(date.today())),  
        (2, 5, 1, str(date.today()))   
    ]

    cur.executemany("INSERT INTO products (name, category, price) VALUES (?, ?, ?)", products)
    cur.executemany("INSERT INTO customers (first_name, last_name, email) VALUES (?, ?, ?)", customers)
    cur.executemany("INSERT INTO orders (customer_id, product_id, quantity, order_date) VALUES (?, ?, ?, ?)", orders)

def run_query(cur,choice):
    if choice == "1":
        cur.execute("SELECT SUM(p.price * o.quantity) FROM orders o JOIN products p ON o.product_id = p.product_id")
        print("Загальний обсяг продажів:", cur.fetchone()[0])
    elif choice == "2":
        cur.execute("""
        SELECT c.first_name, c.last_name, COUNT(o.order_id)
        FROM customers c
        INNER JOIN orders o ON c.customer_id = o.customer_id
        GROUP BY c.customer_id
        """)
        for row in cur.fetchall():
            print(row)
    elif choice == "3":
        cur.execute("""
        SELECT AVG(sub.total) 
        FROM (
            SELECT SUM(p.price * o.quantity) AS total
            FROM orders o
            JOIN products p ON o.product_id = p.product_id
            GROUP BY o.order_id
        ) sub
        """)
        print("Середній чек замовлення:", cur.fetchone()[0])
    elif choice == "4":
        cur.execute("""
        SELECT p.category, COUNT(o.order_id) as cnt
        FROM orders o
        JOIN products p ON o.product_id = p.product_id
        GROUP BY p.category
        ORDER BY cnt DESC
        LIMIT 1
        """)
        print("Найбільш популярна категорія:", cur.fetchone()[0])
    elif choice == "5":
        cur.execute("SELECT category, COUNT(*) FROM products GROUP BY category")
        for row in cur.fetchall():
            print(row)
    elif choice == "6":
        cur.execute("UPDATE products SET price = price * 1.1 WHERE category = 'смартфони'")
        print("Ціни на смартфони оновлено на +10%")

def main():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()


    create_tables(cur)

    cur.execute("SELECT COUNT(*) FROM products")
    if cur.fetchone()[0] == 0:
        insert_sample_data(cur)
        conn.commit()


    while True:
        print("\nМеню")
        print("1 - Загальний обсяг продажів")
        print("2 - Кількість замовлень на кожного клієнта")
        print("3 - Середній чек замовлення")
        print("4 - Найбільш популярна категорія")
        print("5 - Кількість товарів у кожній категорії")
        print("6 - Оновити ціни на смартфони")
        print("0 - Вихід")


        choice = input("Ваш вибір: ")
        if choice == "0":
            break
        run_query(cur, choice)
        conn.commit()

    conn.close()

if __name__ == "__main__":
    main()