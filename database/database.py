import sqlite3
from pathlib import Path
import csv

BASE_DIR = Path(__file__).resolve().parent.parent
DB_NAME = BASE_DIR / "inventory.db"


def get_connection():

    connection = sqlite3.connect(DB_NAME)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def init_db():

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 0
                    CHECK(quantity >= 0),
                purchase_price REAL NOT NULL
                    CHECK(purchase_price >= 0),
                selling_price REAL NOT NULL
                    CHECK(selling_price >= 0),
                minimum_quantity INTEGER NOT NULL DEFAULT 0
                    CHECK(minimum_quantity >= 0),

                FOREIGN KEY (category_id)
                    REFERENCES categories(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,

                transaction_type TEXT NOT NULL
                    CHECK(transaction_type IN ('IN', 'OUT')),

                quantity INTEGER NOT NULL
                    CHECK(quantity > 0),

                unit_price REAL NOT NULL
                    CHECK(unit_price >= 0),

                transaction_date TEXT DEFAULT CURRENT_TIMESTAMP,

                note TEXT,

                FOREIGN KEY (product_id)
                    REFERENCES products(id),

                FOREIGN KEY (user_id)
                    REFERENCES users(id)
            )
        """)

        cursor.execute("PRAGMA table_info(products)")
        product_columns = [row["name"] for row in cursor.fetchall()]

        if "minimum_quantity" not in product_columns:
            cursor.execute("""
                ALTER TABLE products
                ADD COLUMN minimum_quantity INTEGER NOT NULL DEFAULT 0
                CHECK(minimum_quantity >= 0)
            """)

        cursor.execute("UPDATE users SET role = 'admin' WHERE role != 'admin'")

        connection.commit()

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


def add_user(username, password_hash, role):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO users (
                username,
                password_hash,
                role
            )
            VALUES (?, ?, ?)
        """,
            (username, password_hash, role),
        )

        connection.commit()

        return cursor.lastrowid

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


def get_user_by_username(username):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT *
            FROM users
            WHERE username = ?
        """,
            (username,),
        )

        return cursor.fetchone()

    finally:

        connection.close()


def get_user_by_id(user_id):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT *
            FROM users
            WHERE id = ?
        """,
            (user_id,),
        )

        return cursor.fetchone()

    finally:

        connection.close()


def add_category(name):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO categories (name)
            VALUES (?)
        """,
            (name,),
        )

        connection.commit()

        return cursor.lastrowid

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


def get_all_categories():

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM categories
            ORDER BY name
        """)

        return cursor.fetchall()

    finally:

        connection.close()


def add_product(
    name, category_id, quantity, purchase_price, selling_price, minimum_quantity=0
):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO products (
                name,
                category_id,
                quantity,
                purchase_price,
                selling_price,
                minimum_quantity
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """,
            (
                name,
                category_id,
                quantity,
                purchase_price,
                selling_price,
                minimum_quantity,
            ),
        )

        connection.commit()

        return cursor.lastrowid

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


def get_all_products():

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                products.*,
                categories.name AS category_name

            FROM products

            JOIN categories
                ON products.category_id = categories.id

            ORDER BY products.id DESC
        """)

        return cursor.fetchall()

    finally:

        connection.close()


def get_product_by_id(product_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                products.*,
                categories.name AS category_name
            FROM products
            LEFT JOIN categories
                ON products.category_id = categories.id
            WHERE products.id = ?
        """,
            (product_id,),
        )

        return cursor.fetchone()

    finally:
        connection.close()


def search_products(keyword):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                products.*,
                categories.name AS category_name

            FROM products

            JOIN categories
                ON products.category_id = categories.id

            WHERE products.name LIKE ?

            ORDER BY products.name
        """,
            (f"%{keyword}%",),
        )

        return cursor.fetchall()

    finally:

        connection.close()


def update_product(
    product_id,
    name,
    category_id,
    quantity,
    purchase_price,
    selling_price,
    minimum_quantity=0,
):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE products

            SET
                name = ?,
                category_id = ?,
                quantity = ?,
                purchase_price = ?,
                selling_price = ?,
                minimum_quantity = ?

            WHERE id = ?
        """,
            (
                name,
                category_id,
                quantity,
                purchase_price,
                selling_price,
                minimum_quantity,
                product_id,
            ),
        )

        connection.commit()

        return cursor.rowcount > 0

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


def delete_product(product_id):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute(
            """
            DELETE FROM products
            WHERE id = ?
        """,
            (product_id,),
        )

        connection.commit()

        return cursor.rowcount > 0

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


def get_categories_with_product_counts():
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                categories.id,
                categories.name,
                COUNT(products.id) AS products_count
            FROM categories
            LEFT JOIN products
                ON products.category_id = categories.id
            GROUP BY categories.id, categories.name
            ORDER BY categories.name
        """)
        return cursor.fetchall()

    finally:
        connection.close()


def get_low_stock_products():
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                products.*,
                categories.name AS category_name
            FROM products
            JOIN categories
                ON products.category_id = categories.id
            WHERE products.minimum_quantity > 0
                AND products.quantity < products.minimum_quantity
            ORDER BY products.quantity ASC, products.name ASC
        """)
        return cursor.fetchall()

    finally:
        connection.close()


def update_stock_and_record_transaction(
    product_id, user_id, transaction_type, quantity, unit_price, note
):

    if transaction_type not in ("IN", "OUT"):
        raise ValueError("Invalid transaction type")

    if not isinstance(quantity, int) or isinstance(quantity, bool):
        raise ValueError("Quantity must be an integer")

    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    if unit_price < 0:
        raise ValueError("Unit price cannot be negative")

    connection = get_connection()

    try:

        cursor = connection.cursor()

        if transaction_type == "IN":
            stock_change = quantity
        else:
            stock_change = -quantity

        cursor.execute(
            """
            UPDATE products

            SET quantity = quantity + ?

            WHERE id = ?
                AND quantity + ? >= 0
        """,
            (stock_change, product_id, stock_change),
        )

        if cursor.rowcount == 0:

            raise ValueError("Product not found or insufficient stock")

        cursor.execute(
            """
            INSERT INTO stock_transactions (
                product_id,
                user_id,
                transaction_type,
                quantity,
                unit_price,
                note
            )

            VALUES (?, ?, ?, ?, ?, ?)
        """,
            (product_id, user_id, transaction_type, quantity, unit_price, note),
        )

        connection.commit()

        return True

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


def get_transactions():

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                stock_transactions.*,

                products.name AS product_name,

                users.username AS username

            FROM stock_transactions

            JOIN products
                ON stock_transactions.product_id = products.id

            JOIN users
                ON stock_transactions.user_id = users.id

            ORDER BY stock_transactions.transaction_date ASC, stock_transactions.id ASC
        """)

        return cursor.fetchall()

    finally:

        connection.close()


def get_dashboard_stats():

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT

                (SELECT COUNT(*)
                    FROM products
) AS total_products,

                (SELECT COUNT(*)
                    FROM categories) AS total_categories,

                (SELECT COALESCE(SUM(quantity), 0)
                    FROM products
) AS total_stock_quantity,

                (SELECT COUNT(*)
                    FROM stock_transactions) AS total_transactions

        """)

        result = cursor.fetchone()

        return dict(result)

    finally:

        connection.close()


def export_transactions_csv(file_path):

    transactions = get_transactions()

    try:

        with open(file_path, "w", newline="", encoding="utf-8-sig") as file:

            fieldnames = [
                "id",
                "product_id",
                "product_name",
                "user_id",
                "username",
                "transaction_type",
                "quantity",
                "unit_price",
                "total_price",
                "transaction_date",
                "note",
            ]

            writer = csv.DictWriter(file, fieldnames=fieldnames)

            writer.writeheader()

            for transaction in transactions:

                row = dict(transaction)
                row["total_price"] = row["quantity"] * row["unit_price"]
                writer.writerow(row)

        return True

    except OSError:

        raise


def move_products_and_delete_category(old_category_id, new_category_id=None):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("SELECT id FROM categories WHERE id = ?", (old_category_id,))

        if cursor.fetchone() is None:
            raise ValueError("Category not found.")

        cursor.execute(
            "SELECT COUNT(*) FROM products WHERE category_id = ?", (old_category_id,)
        )

        products_count = cursor.fetchone()[0]

        if products_count > 0:
            if new_category_id is None:
                raise ValueError("Choose another category first.")

            if old_category_id == new_category_id:
                raise ValueError("Choose a different category.")

            cursor.execute("SELECT id FROM categories WHERE id = ?", (new_category_id,))

            if cursor.fetchone() is None:
                raise ValueError("The new category does not exist.")

            cursor.execute(
                """
                UPDATE products
                SET category_id = ?
                WHERE category_id = ?
            """,
                (new_category_id, old_category_id),
            )

        cursor.execute("DELETE FROM categories WHERE id = ?", (old_category_id,))

        connection.commit()

        return products_count

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
