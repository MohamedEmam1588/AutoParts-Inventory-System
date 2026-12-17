from database import database
import hashlib
import hmac
import secrets


class ValidationError(Exception):
    pass


class Product:

    def __init__(
        self,
        id,
        name,
        category_id,
        quantity,
        purchase_price,
        selling_price
    ):

        self.id = id
        self.name = name
        self.category_id = category_id
        self.quantity = quantity
        self.purchase_price = purchase_price
        self.selling_price = selling_price


class Category:

    def __init__(self, id, name):

        self.id = id
        self.name = name


class StockTransaction:

    def __init__(
        self,
        id,
        product_id,
        user_id,
        transaction_type,
        quantity,
        unit_price,
        transaction_date,
        note
    ):

        self.id = id
        self.product_id = product_id
        self.user_id = user_id
        self.transaction_type = transaction_type
        self.quantity = quantity
        self.unit_price = unit_price
        self.transaction_date = transaction_date
        self.note = note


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

    if price < 0:
        raise ValidationError(f"{field_name} cannot be negative")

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
    selling_price
):

    if not isinstance(name, str) or not name.strip():
        raise ValidationError("Product name is required")

    validate_positive_id(category_id, "Category ID")

    validate_quantity(quantity, allow_zero=True)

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
            selling_price
        )

        return product_id

    except Exception as error:

        raise ValidationError(str(error))


def stock_in(product_id, quantity, user_id, note=""):

    validate_positive_id(product_id, "Product ID")
    validate_positive_id(user_id, "User ID")
    validate_quantity(quantity)

    product = database.get_product_by_id(product_id)

    if product is None:
        raise ValidationError("Product does not exist")

    user = database.get_user_by_id(user_id)

    if user is None:
        raise ValidationError("User does not exist")

    unit_price = product["purchase_price"]

    try:

        database.update_stock_and_record_transaction(
            product_id,
            user_id,
            "IN",
            quantity,
            unit_price,
            note
        )

        return True

    except (ValueError, Exception) as error:

        raise ValidationError(str(error))


def sell_product(product_id, quantity, user_id, note=""):
        validate_positive_id(product_id, "Product ID")
        validate_positive_id(user_id, "User ID")
        validate_quantity(quantity)

        product = database.get_product_by_id(product_id)

        if product is None:
            raise ValidationError("Product does not exist")

        user = database.get_user_by_id(user_id)

        if user is None:
            raise ValidationError("User does not exist")

        if quantity > product["quantity"]:
            raise ValidationError("Insufficient stock")

        unit_price = product["selling_price"]

        try:

            database.update_stock_and_record_transaction(
                product_id,
                user_id,
                "OUT",
                quantity,
                unit_price,
                note
            )

            return True

        except (ValueError, Exception) as error:

            raise ValidationError(str(error))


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
    selling_price
):
    name = name.strip()

    if not name:
        raise ValidationError("Product name is required.")

    validate_positive_id(product_id, "Product ID")
    validate_positive_id(category_id, "Category ID")
    validate_quantity(quantity)
    purchase_price = validate_price(purchase_price, "Purchase price")
    selling_price = validate_price(selling_price, "Selling price")

    try:
        database.update_product(
            product_id,
            name,
            category_id,
            quantity,
            purchase_price,
            selling_price
        )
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

