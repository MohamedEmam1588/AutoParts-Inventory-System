from database import database
import hashlib
import hmac
import secrets
import math
import sqlite3

class ValidationError(Exception):
    pass


def hash_password(password):

    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        600000
    ).hex()

    return f"pbkdf2_sha256${salt}${password_hash}"


def verify_password(password, stored_hash):

    try:

        algorithm, salt, expected_hash = stored_hash.split("$")

        if algorithm != "pbkdf2_sha256":
            return False

        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            600000
        ).hex()

        return hmac.compare_digest(
            actual_hash,
            expected_hash
        )

    except (ValueError, AttributeError):

        return False


def validate_positive_id(value, field_name):

    if not isinstance(value, int) or isinstance(value, bool):
        raise ValidationError(f"{field_name} must be an integer")

    if value <= 0:
        raise ValidationError(f"{field_name} must be greater than zero")


def validate_quantity(quantity, allow_zero=False):

    if not isinstance(quantity, int) or isinstance(quantity, bool):
        raise ValidationError("Quantity must be an integer")

    if allow_zero:

        if quantity < 0:
            raise ValidationError("Quantity cannot be negative")

    else:

        if quantity <= 0:
            raise ValidationError("Quantity must be greater than zero")


def validate_price(price, field_name):
    try:
        
        price = float(price)
    except (ValueError, TypeError):
        
        raise ValidationError(f"{field_name} must be a number")

    if not math.isfinite(price) or price <= 0:
        
        raise ValidationError(f"{field_name} must be greater than zero")

    return price


def login(username, password):

    if not username or not password:
        raise ValidationError("Username and password are required")

    user = database.get_user_by_username(username)

    if user is None or user["role"] != "admin":
        raise ValidationError("Invalid username or password")

    if not verify_password(password, user["password_hash"]):
        raise ValidationError("Invalid username or password")

    return user


def add_product_service(
    name,
    category_id,
    quantity,
    purchase_price,
    selling_price,
    minimum_quantity=0
):

    if not isinstance(name, str) or not name.strip():
        raise ValidationError("Product name is required")

    validate_positive_id(category_id, "Category ID")

    validate_quantity(quantity, allow_zero=True)
    validate_quantity(minimum_quantity, allow_zero=True)

    purchase_price = validate_price(
        purchase_price,
        "Purchase price"
    )

    selling_price = validate_price(
        selling_price,
        "Selling price"
    )

    categories = database.get_all_categories()

    category_exists = any(
        category["id"] == category_id
        for category in categories
    )

    if not category_exists:
        raise ValidationError("Category does not exist")

    try:

        product_id = database.add_product(
            name.strip(),
            category_id,
            quantity,
            purchase_price,
            selling_price,
            minimum_quantity
        )

        return product_id

    except Exception as error:

        raise ValidationError(str(error))


def stock_in(product_id, quantity, user_id, note=""):
    validate_positive_id(product_id, "Product ID")
    validate_positive_id(user_id, "User ID")
    validate_quantity(quantity)

    try:
        product = database.get_product_by_id(product_id)
        if product is None:
            raise ValidationError("Product not found. Refresh the product list.")

        user = database.get_user_by_id(user_id)
        if user is None:
            raise ValidationError("User not found. Please log in again.")

        database.update_stock_and_record_transaction(
            product_id,
            user_id,
            "IN",
            quantity,
            product["purchase_price"],
            note
        )

    except sqlite3.Error as error:
        raise ValidationError("Database error. Please try again.") from error
    except ValueError as error:
        raise ValidationError("Could not update stock. Refresh the product list.") from error

    return True


def sell_product(product_id, quantity, user_id, note=""):
    validate_positive_id(product_id, "Product ID")
    validate_positive_id(user_id, "User ID")
    validate_quantity(quantity)

    try:
        product = database.get_product_by_id(product_id)
        if product is None:
            raise ValidationError("Product not found. Refresh the product list.")

        user = database.get_user_by_id(user_id)
        if user is None:
            raise ValidationError("User not found. Please log in again.")

        if quantity > product["quantity"]:
            raise ValidationError("Insufficient stock.")

        database.update_stock_and_record_transaction(
            product_id,
            user_id,
            "OUT",
            quantity,
            product["selling_price"],
            note
        )

    except sqlite3.Error as error:
        raise ValidationError("Database error. Please try again.") from error
    except ValueError as error:
        raise ValidationError("Could not complete the sale. Check available stock.") from error

    return True


def get_dashboard_data():

    return database.get_dashboard_stats()


def add_category_service(name):
    name = name.strip()

    if not name:
        raise ValidationError("Category name is required.")

    try:
        database.add_category(name)
    except Exception as error:
        raise ValidationError(str(error))


def update_product_service(
    product_id,
    name,
    category_id,
    quantity,
    purchase_price,
    selling_price,
    minimum_quantity=0
):
    name = name.strip()

    if not name:
        raise ValidationError("Product name is required.")

    validate_positive_id(product_id, "Product ID")
    validate_positive_id(category_id, "Category ID")
    validate_quantity(quantity, allow_zero=True)
    validate_quantity(minimum_quantity, allow_zero=True)
    purchase_price = validate_price(purchase_price, "Purchase price")
    selling_price = validate_price(selling_price, "Selling price")

    try:
        updated = database.update_product(
            product_id,
            name,
            category_id,
            quantity,
            purchase_price,
            selling_price,
            minimum_quantity
        )
        if not updated:
            raise ValidationError("Product not found.")
    except Exception as error:
        raise ValidationError(str(error))


def ensure_default_admin():
    """Create the initial Mohamed account only when it does not exist."""
    user = database.get_user_by_username("Mohamed")
    if user is None:
        return database.add_user("Mohamed", hash_password("12345"), "admin")
    return user["id"]


def register_user(username, password, confirm_password):
    username = (username or "").strip()
    if not username:
        raise ValidationError("Username is required.")
    if len(username) > 40:
        raise ValidationError("Username must be 40 characters or fewer.")
    if not password:
        raise ValidationError("Password is required.")
    if len(password) < 5:
        raise ValidationError("Password must be at least 5 characters.")
    if password != confirm_password:
        raise ValidationError("Passwords do not match.")
    try:
        return database.add_user(username, hash_password(password), "admin")
    except Exception as error:
        message = str(error).lower()
        if "unique" in message or "username" in message:
            raise ValidationError("This username is already taken.")
        raise ValidationError(str(error))



def init_db():
    database.init_db()


def get_dashboard_stats():
    return database.get_dashboard_stats()


def get_low_stock_products():
    return database.get_low_stock_products()


def get_transactions():
    return database.get_transactions()


def get_all_products():
    return database.get_all_products()


def search_products(keyword):
    return database.search_products(keyword)


def get_product_by_id(product_id):
    validate_positive_id(product_id, "Product ID")
    return database.get_product_by_id(product_id)


def get_all_categories():
    return database.get_all_categories()


def get_categories_with_product_counts():
    return database.get_categories_with_product_counts()


def get_category_product_count(category_id):
    validate_positive_id(category_id, "Category ID")
    for category in database.get_categories_with_product_counts():
        if category["id"] == category_id:
            return category["products_count"]
    raise ValidationError("Category not found.")


def move_products_and_delete_category(old_category_id, new_category_id=None):
    validate_positive_id(old_category_id, "Category ID")
    if new_category_id is not None:
        validate_positive_id(new_category_id, "New category ID")
    try:
        return database.move_products_and_delete_category(old_category_id, new_category_id)
    except Exception as error:
        raise ValidationError(str(error)) from error


def delete_product(product_id):
    validate_positive_id(product_id, "Product ID")
    try:
        return database.delete_product(product_id)
    except sqlite3.IntegrityError as error:
        if "FOREIGN KEY" in str(error):
            raise ValidationError(
                "This product has transaction history and cannot be deleted."
            ) from error
        raise ValidationError("Could not delete the product.") from error


def export_transactions_csv(file_path):
    return database.export_transactions_csv(file_path)
