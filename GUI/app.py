import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog

from backend import services


class InventoryApp:

    def __init__(self, root):

        self.root = root
        self.root.title("AutoParts Inventory System")
        self.root.geometry("1200x750")
        self.root.minsize(1000, 650)

        self.current_user = None

        self.colors = {
            "primary": "#2563EB",
            "secondary": "#1E293B",
            "background": "#F1F5F9",
            "white": "#FFFFFF",
            "text": "#1E293B",
            "muted": "#64748B",
            "success": "#16A34A",
            "danger": "#DC2626"
        }

        self.setup_style()

        services.init_db()
        services.ensure_default_admin()

        self.show_login()


    def setup_style(self):

        style = ttk.Style()

        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="white",
            foreground="#1E293B",
            rowheight=32,
            fieldbackground="white",
            font=("Segoe UI", 10)
        )

        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background="#E2E8F0",
            foreground="#1E293B"
        )

        style.map(
            "Treeview",
            background=[("selected", "#BFDBFE")],
            foreground=[("selected", "#1E293B")]
        )


    def clear_window(self):

        for widget in self.root.winfo_children():
            widget.destroy()

    def create_button(self, parent, text, command, color=None):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color or self.colors["primary"],
            fg="white",
            activebackground=color or self.colors["primary"],
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=15,
            pady=9,
            cursor="hand2"
        )

    def create_title(self, parent, text):

        tk.Label(
            parent,
            text=text,
            font=("Segoe UI", 22, "bold"),
            bg=self.colors["background"],
            fg=self.colors["text"]
        ).pack(anchor="w", padx=25, pady=(20, 15))


    def show_login(self):

        self.clear_window()

        self.root.configure(bg=self.colors["background"])

        container = tk.Frame(
            self.root,
            bg="white",
            padx=45,
            pady=40
        )

        container.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        tk.Label(
            container,
            text="AutoParts",
            font=("Segoe UI", 27, "bold"),
            bg="white",
            fg=self.colors["primary"]
        ).pack(pady=(0, 5))

        tk.Label(
            container,
            text="Inventory Management System",
            font=("Segoe UI", 10),
            bg="white",
            fg=self.colors["muted"]
        ).pack(pady=(0, 25))

        tk.Label(
            container,
            text="Username",
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        self.username_entry = ttk.Entry(
            container,
            width=35,
            font=("Segoe UI", 11)
        )
        self.username_entry.pack(pady=(5, 15), ipady=6)

        tk.Label(
            container,
            text="Password",
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        self.password_entry = ttk.Entry(
            container,
            width=35,
            show="*",
            font=("Segoe UI", 11)
        )
        self.password_entry.pack(pady=(5, 20), ipady=6)

        self.create_button(
            container,
            "Login",
            self.login
        ).pack(fill="x")

        self.create_button(
            container,
            "Sign Up",
            self.show_signup,
            "#64748B"
        ).pack(fill="x", pady=(8, 0))

        self.password_entry.bind(
            "<Return>",
            lambda event: self.login()
        )

        self.username_entry.focus()

    def show_signup(self):
        self.clear_window()
        self.root.configure(bg=self.colors["background"])

        container = tk.Frame(self.root, bg="white", padx=45, pady=35)
        container.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(container, text="Create Account", font=("Segoe UI", 23, "bold"),
                bg="white", fg=self.colors["primary"]).pack(pady=(0, 20))

        entries = {}
        for label, key, hidden in [
            ("Username", "username", False),
            ("Password", "password", True),
            ("Confirm Password", "confirm", True)
        ]:
            tk.Label(container, text=label, bg="white", font=("Segoe UI", 10, "bold")).pack(anchor="w")
            entry = ttk.Entry(container, width=35, font=("Segoe UI", 11), show="*" if hidden else "")
            entry.pack(pady=(5, 13), ipady=5)
            entries[key] = entry

        def create_account():
            try:
                services.register_user(
                    entries["username"].get(),
                    entries["password"].get(),
                    entries["confirm"].get()
                )
                messagebox.showinfo("Success", "Account created. You can now log in.")
                self.show_login()
            except Exception as error:
                messagebox.showerror("Sign Up Failed", str(error), parent=container)

        self.create_button(container, "Create Account", create_account).pack(fill="x", pady=(5, 8))
        self.create_button(container, "Back to Login", self.show_login, "#64748B").pack(fill="x")
        entries["username"].focus()

    def login(self):

        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        try:

            if not username or not password:
                raise ValueError("Enter username and password.")

            user = services.login(username, password)

            if not user:
                raise ValueError("Invalid username or password.")

            self.current_user = user

            self.show_dashboard()

        except Exception as error:

            messagebox.showerror(
                "Login Failed",
                str(error)
            )

    def logout(self):

        result = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        )

        if result:

            self.current_user = None
            self.show_login()


    def build_layout(self, page_title):

        self.clear_window()

        self.root.configure(bg=self.colors["background"])

        sidebar = tk.Frame(
            self.root,
            bg=self.colors["secondary"],
            width=220
        )

        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="AutoParts",
            font=("Segoe UI", 21, "bold"),
            bg=self.colors["secondary"],
            fg="white"
        ).pack(pady=(30, 5))

        tk.Label(
            sidebar,
            text="Inventory System",
            font=("Segoe UI", 9),
            bg=self.colors["secondary"],
            fg="#94A3B8"
        ).pack(pady=(0, 30))

        menu_items = [
            ("Dashboard", self.show_dashboard),
            ("Products", self.show_products),
            ("Categories", self.show_categories),
            ("Stock In", self.show_stock_in),
            ("Sales", self.show_sale),
            ("Reports", self.show_reports)
        ]

        for text, command in menu_items:

            tk.Button(
                sidebar,
                text=text,
                command=command,
                bg=self.colors["secondary"],
                fg="white",
                activebackground="#334155",
                activeforeground="white",
                relief="flat",
                anchor="w",
                padx=25,
                pady=13,
                font=("Segoe UI", 11),
                cursor="hand2"
            ).pack(fill="x")

        tk.Button(
            sidebar,
            text="Logout",
            command=self.logout,
            bg=self.colors["secondary"],
            fg="#FCA5A5",
            activebackground="#334155",
            relief="flat",
            anchor="w",
            padx=25,
            pady=13,
            font=("Segoe UI", 11),
            cursor="hand2"
        ).pack(side="bottom", fill="x", pady=15)

        main = tk.Frame(
            self.root,
            bg=self.colors["background"]
        )

        main.pack(
            side="right",
            fill="both",
            expand=True
        )

        header = tk.Frame(
            main,
            bg="white",
            height=65
        )

        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text=page_title,
            font=("Segoe UI", 15, "bold"),
            bg="white",
            fg=self.colors["text"]
        ).pack(side="left", padx=25)

        username = self.current_user["username"]

        tk.Label(
            header,
            text=f"Welcome, {username}",
            font=("Segoe UI", 10),
            bg="white",
            fg=self.colors["muted"]
        ).pack(side="right", padx=25)

        content = tk.Frame(
            main,
            bg=self.colors["background"]
        )

        content.pack(fill="both", expand=True)

        return content


    def show_dashboard(self):

        content = self.build_layout("Dashboard")
        self.create_title(content, "Dashboard Overview")

        try:
            stats = services.get_dashboard_stats()

            cards_frame = tk.Frame(
                content,
                bg=self.colors["background"]
            )
            cards_frame.pack(fill="x", padx=25)

            cards = [
                ("Total Products", stats["total_products"], "#2563EB"),
                ("Categories", stats["total_categories"], "#7C3AED"),
                ("Stock Quantity", stats["total_stock_quantity"], "#16A34A"),
                ("Transactions", stats["total_transactions"], "#EA580C")
            ]

            for title, value, color in cards:
                card = tk.Frame(
                    cards_frame,
                    bg="white",
                    padx=18,
                    pady=15
                )
                card.pack(
                    side="left",
                    fill="both",
                    expand=True,
                    padx=6
                )

                tk.Label(
                    card,
                    text=title,
                    font=("Segoe UI", 10),
                    bg="white",
                    fg=self.colors["muted"]
                ).pack(anchor="w")

                tk.Label(
                    card,
                    text=str(value),
                    font=("Segoe UI", 22, "bold"),
                    bg="white",
                    fg=color
                ).pack(anchor="w", pady=(6, 0))

            panels = tk.Frame(content, bg=self.colors["background"])
            panels.pack(fill="both", expand=True, padx=25, pady=18)

            low_frame = tk.Frame(panels, bg="white")
            low_frame.pack(side="left", fill="both", expand=True, padx=(0, 7))

            tk.Label(
                low_frame,
                text="Low Stock",
                font=("Segoe UI", 14, "bold"),
                bg="white",
                fg=self.colors["danger"]
            ).pack(anchor="w", padx=12, pady=12)

            low_columns = ("product", "quantity", "minimum")
            low_tree = ttk.Treeview(
                low_frame,
                columns=low_columns,
                show="headings",
                height=12
            )

            for column, heading, width in [
                ("product", "Product", 150),
                ("quantity", "Qty", 65),
                ("minimum", "Minimum", 75)
            ]:
                low_tree.heading(column, text=heading)
                low_tree.column(column, width=width, anchor="center")

            low_tree.pack(fill="both", expand=True, padx=8, pady=(0, 10))

            low_products = services.get_low_stock_products()
            for product in low_products:
                low_tree.insert(
                    "",
                    "end",
                    values=(
                        product["name"],
                        product["quantity"],
                        product["minimum_quantity"]
                    )
                )

            if not low_products:
                tk.Label(
                    low_frame,
                    text="No low-stock products.",
                    bg="white",
                    fg=self.colors["success"],
                    font=("Segoe UI", 10)
                ).pack(pady=(0, 12))

            transactions_frame = tk.Frame(panels, bg="white")
            transactions_frame.pack(side="right", fill="both", expand=True, padx=(7, 0))

            tk.Label(
                transactions_frame,
                text="Recent Transactions",
                font=("Segoe UI", 14, "bold"),
                bg="white",
                fg=self.colors["text"]
            ).pack(anchor="w", padx=12, pady=12)

            columns = ("product", "type", "quantity", "date")
            tree = ttk.Treeview(
                transactions_frame,
                columns=columns,
                show="headings",
                height=12
            )

            headings = {
                "product": "Product",
                "type": "Type",
                "quantity": "Qty",
                "date": "Date"
            }

            for column, heading in headings.items():
                tree.heading(column, text=heading)
                tree.column(column, width=105, anchor="center")

            tree.pack(fill="both", expand=True, padx=8, pady=(0, 10))

            transactions = services.get_transactions()
            for transaction in reversed(transactions[-10:]):
                tree.insert(
                    "",
                    "end",
                    values=(
                        transaction["product_name"],
                        transaction["transaction_type"],
                        transaction["quantity"],
                        transaction["transaction_date"]
                    )
                )

        except Exception as error:
            messagebox.showerror(
                "Dashboard Error",
                str(error)
            )


    def show_products(self):

        content = self.build_layout("Products")

        self.create_title(content, "Products Management")

        toolbar = tk.Frame(
            content,
            bg=self.colors["background"]
        )
        toolbar.pack(fill="x", padx=25, pady=10)

        self.search_entry = ttk.Entry(
            toolbar,
            width=30,
            font=("Segoe UI", 11)
        )
        self.search_entry.pack(side="left", padx=(0, 8), ipady=5)

        self.create_button(
            toolbar,
            "Search",
            self.search_products
        ).pack(side="left", padx=4)

        self.create_button(
            toolbar,
            "Show All",
            self.load_products,
            "#64748B"
        ).pack(side="left", padx=4)

        self.create_button(
            toolbar,
            "Add Product",
            self.add_product_dialog,
            self.colors["success"]
        ).pack(side="right", padx=4)

        self.create_button(
            toolbar,
            "+ Category",
            self.add_category_dialog,
            "#7C3AED"
        ).pack(side="right", padx=4)

        self.create_button(
            toolbar,
            "Delete Category",
            self.delete_category_dialog,
            self.colors["danger"]
        ).pack(side="right", padx=4)

        table_frame = tk.Frame(content, bg="white")
        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        columns = (
            "serial",
            "id",
            "name",
            "category_name",
            "quantity",
            "minimum_quantity",
            "purchase_price",
            "selling_price"
        )

        self.products_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "serial": "Serial No.",
            "id": "Database ID",
            "name": "Product Name",
            "category_name": "Category",
            "quantity": "Quantity",
            "minimum_quantity": "Minimum Quantity",
            "purchase_price": "Purchase Price",
            "selling_price": "Selling Price"
        }

        for column, heading in headings.items():

            self.products_tree.heading(column, text=heading)
            self.products_tree.column(
                column,
                width=140,
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.products_tree.yview
        )

        self.products_tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.products_tree.pack(
            side="left",
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        scrollbar.pack(side="right", fill="y")

        buttons = tk.Frame(
            content,
            bg=self.colors["background"]
        )
        buttons.pack(fill="x", padx=25, pady=(5, 20))

        self.create_button(
            buttons,
            "Edit Selected",
            self.edit_product_dialog,
            "#D97706"
        ).pack(side="left", padx=5)

        self.create_button(
            buttons,
            "Delete Selected",
            self.delete_selected_product,
            self.colors["danger"]
        ).pack(side="left", padx=5)

        self.load_products()

    def load_products(self):

        for item in self.products_tree.get_children():
            self.products_tree.delete(item)

        products = services.get_all_products()

        self.display_products(products)

    def display_products(self, products):

        for serial_number, product in enumerate(products, start=1):

            self.products_tree.insert(
                "",
                "end",
                values=(
                    serial_number,
                    product["id"],
                    product["name"],
                    product["category_name"],
                    product["quantity"],
                    product["minimum_quantity"],
                    product["purchase_price"],
                    product["selling_price"]
                )
            )

    def search_products(self):

        keyword = self.search_entry.get().strip()

        for item in self.products_tree.get_children():
            self.products_tree.delete(item)

        products = services.search_products(keyword)

        self.display_products(products)

    def show_categories(self):

        content = self.build_layout("Categories")
        self.create_title(content, "Categories Overview")

        toolbar = tk.Frame(content, bg=self.colors["background"])
        toolbar.pack(fill="x", padx=25, pady=10)

        self.create_button(
            toolbar,
            "Refresh",
            self.show_categories,
            "#64748B"
        ).pack(side="right")

        table_frame = tk.Frame(content, bg="white")
        table_frame.pack(fill="both", expand=True, padx=25, pady=10)

        columns = ("id", "name", "products_count")
        tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "id": "ID",
            "name": "Category Name",
            "products_count": "Number of Products"
        }

        for column, heading in headings.items():
            tree.heading(column, text=heading)
            tree.column(column, width=180, anchor="center")

        tree.pack(fill="both", expand=True, padx=10, pady=10)

        try:
            categories = services.get_categories_with_product_counts()

            for category in categories:
                tree.insert(
                    "",
                    "end",
                    values=(
                        category["id"],
                        category["name"],
                        category["products_count"]
                    )
                )

        except Exception as error:
            messagebox.showerror("Categories Error", str(error))


    def add_category_dialog(self):

        window = tk.Toplevel(self.root)
        window.title("Add Category")
        window.geometry("350x220")
        window.resizable(False, False)
        window.transient(self.root)
        window.grab_set()
        window.configure(bg="white")

        tk.Label(
            window,
            text="New Category",
            font=("Segoe UI", 17, "bold"),
            bg="white",
            fg=self.colors["text"]
        ).pack(pady=20)

        entry = ttk.Entry(
            window,
            font=("Segoe UI", 11),
            width=30
        )
        entry.pack(pady=10, ipady=5)

        def save_category():

            try:

                name = entry.get().strip()

                if not name:
                    raise ValueError("Category name is required.")

                services.add_category_service(name)

                window.destroy()

                messagebox.showinfo(
                    "Success",
                    "Category added successfully."
                )

            except Exception as error:

                messagebox.showerror(
                    "Error",
                    str(error),
                    parent=window
                )

        self.create_button(
            window,
            "Save Category",
            save_category
        ).pack(fill="x", padx=30, pady=15)

    def delete_category_dialog(self):

        categories = services.get_all_categories()

        if not categories:
            messagebox.showwarning(
                "No Categories",
                "There are no categories to delete."
            )
            return

        window = tk.Toplevel(self.root)
        window.title("Delete Category")
        window.geometry("420x330")
        window.resizable(False, False)
        window.transient(self.root)
        window.grab_set()

        tk.Label(
            window,
            text="Delete Category",
            font=("Segoe UI", 16, "bold")
        ).pack(pady=15)

        category_options = {
            category["name"]: category["id"]
            for category in categories
        }

        tk.Label(window, text="Category to delete:").pack(pady=5)

        old_combo = ttk.Combobox(
            window,
            values=list(category_options.keys()),
            state="readonly"
        )
        old_combo.pack(fill="x", padx=25)
        old_combo.current(0)

        tk.Label(
            window,
            text="Move its products to:"
        ).pack(pady=12)

        new_combo = ttk.Combobox(
            window,
            values=[],
            state="readonly"
        )
        new_combo.pack(fill="x", padx=25)

        info_label = tk.Label(
            window,
            text="",
            font=("Segoe UI", 9)
        )
        info_label.pack(pady=10)

        def update_options(event=None):

            old_name = old_combo.get()
            old_id = category_options[old_name]

            available_categories = {
                name: category_id
                for name, category_id in category_options.items()
                if category_id != old_id
            }

            new_combo["values"] = list(available_categories.keys())

            if available_categories:
                new_combo.current(0)
            else:
                new_combo.set("")

            count = services.get_category_product_count(old_id)

            if count > 0:
                info_label.config(
                    text=f"{count} product(s) will be moved."
                )
                if available_categories:
                    new_combo.config(state="readonly")
                else:
                    new_combo.config(state="disabled")
                    info_label.config(
                        text="Move or delete the products first. No other category exists."
                    )
            else:
                info_label.config(
                    text="This category has no products."
                )
                new_combo.config(state="disabled")

        def confirm_delete():

            old_name = old_combo.get()
            old_id = category_options[old_name]

            new_name = new_combo.get()
            new_id = category_options.get(new_name)

            try:
                count = services.get_category_product_count(old_id)
            except Exception as error:
                messagebox.showerror("Delete Error", str(error), parent=window)
                return

            if count > 0 and new_id is None:
                messagebox.showwarning(
                    "Cannot Delete Category",
                    "This category contains products. Create another category to move them to first.",
                    parent=window
                )
                return

            detail = (
                "Its products will be moved to the selected category."
                if count > 0 else "This category has no products."
            )
            confirm = messagebox.askyesno(
                "Confirm Delete",
                f"Delete '{old_name}'?\n\n" + detail,
                parent=window
            )

            if not confirm:
                return

            try:
                moved_count = services.move_products_and_delete_category(
                    old_id,
                    new_id if count > 0 else None
                )

                window.destroy()

                self.show_categories()

                messagebox.showinfo(
                    "Success",
                    f"Category deleted successfully.\n"
                    f"{moved_count} product(s) moved."
                )

            except Exception as error:
                messagebox.showerror(
                    "Delete Error",
                    str(error),
                    parent=window
                )

        old_combo.bind("<<ComboboxSelected>>", update_options)

        self.create_button(
            window,
            "Confirm Delete",
            confirm_delete,
            self.colors["danger"]
        ).pack(fill="x", padx=25, pady=15)

        update_options()


    def product_form(self, product=None):

        is_edit = product is not None

        window = tk.Toplevel(self.root)
        window.title("Edit Product" if is_edit else "Add Product")
        window.geometry("430x680")
        window.resizable(False, False)
        window.transient(self.root)
        window.grab_set()
        window.configure(bg="white")

        tk.Label(
            window,
            text="Edit Product" if is_edit else "New Product",
            font=("Segoe UI", 18, "bold"),
            bg="white",
            fg=self.colors["text"]
        ).pack(pady=15)

        form = tk.Frame(window, bg="white", padx=30)
        form.pack(fill="both", expand=True)

        def create_label(text):

            tk.Label(
                form,
                text=text,
                font=("Segoe UI", 10, "bold"),
                bg="white",
                fg=self.colors["text"]
            ).pack(anchor="w", pady=(8, 4))

        create_label("Product Name")

        name_entry = ttk.Entry(form, font=("Segoe UI", 11))
        name_entry.pack(fill="x", ipady=5)

        create_label("Category")

        categories = services.get_all_categories()

        category_options = {
            category["name"]: category["id"]
            for category in categories
        }

        category_combo = ttk.Combobox(
            form,
            values=list(category_options.keys()),
            state="readonly",
            font=("Segoe UI", 11)
        )
        category_combo.pack(fill="x", ipady=5)

        create_label("Quantity")

        quantity_entry = ttk.Entry(form, font=("Segoe UI", 11))
        quantity_entry.pack(fill="x", ipady=5)

        create_label("Minimum Quantity")

        minimum_quantity_entry = ttk.Entry(form, font=("Segoe UI", 11))
        minimum_quantity_entry.pack(fill="x", ipady=5)

        create_label("Purchase Price")

        purchase_entry = ttk.Entry(form, font=("Segoe UI", 11))
        purchase_entry.pack(fill="x", ipady=5)

        create_label("Selling Price")

        selling_entry = ttk.Entry(form, font=("Segoe UI", 11))
        selling_entry.pack(fill="x", ipady=5)

        if is_edit:

            name_entry.insert(0, product["name"])
            category_combo.set(product["category_name"])
            quantity_entry.insert(0, str(product["quantity"]))
            minimum_quantity_entry.insert(0, str(product["minimum_quantity"]))
            purchase_entry.insert(0, str(product["purchase_price"]))
            selling_entry.insert(0, str(product["selling_price"]))

        elif category_options:

            category_combo.current(0)

        def save_product():

            try:

                name = name_entry.get().strip()
                category_name = category_combo.get()

                if not name:
                    raise ValueError("Product name is required.")

                if category_name not in category_options:
                    raise ValueError("Please select a category.")

                category_id = int(category_options[category_name])
                quantity = int(quantity_entry.get())
                minimum_quantity = int(minimum_quantity_entry.get())
                purchase_price = services.validate_price(
                purchase_entry.get(), "Purchase price"
                )
                selling_price = services.validate_price(
                selling_entry.get(), "Selling price"
                )

                if quantity < 0:
                    raise ValueError("Quantity cannot be negative.")

                if minimum_quantity < 0:
                    raise ValueError("Minimum quantity cannot be negative.")

                if purchase_price < 0 or selling_price < 0:
                    raise ValueError("Prices cannot be negative.")

                if is_edit:

                    services.update_product_service(
                        product["id"],
                        name,
                        category_id,
                        quantity,
                        purchase_price,
                        selling_price,
                        minimum_quantity
                    )

                    message = "Product updated successfully."

                else:

                    services.add_product_service(
                        name,
                        category_id,
                        quantity,
                        purchase_price,
                        selling_price,
                        minimum_quantity
                    )

                    message = "Product added successfully."

                window.destroy()

                self.load_products()

                messagebox.showinfo("Success", message)

            except ValueError as error:

                messagebox.showerror(
                    "Invalid Data",
                    str(error),
                    parent=window
                )

            except Exception as error:

                messagebox.showerror(
                    "Error",
                    str(error),
                    parent=window
                )

        self.create_button(
            window,
            "Save Product",
            save_product
        ).pack(fill="x", padx=30, pady=15)

    def add_product_dialog(self):

        categories = services.get_all_categories()

        if not categories:

            messagebox.showwarning(
                "No Categories",
                "Please add a category first."
            )
            return

        self.product_form()

    def edit_product_dialog(self):

        selected = self.products_tree.selection()

        if not selected:

            messagebox.showwarning(
                "Selection Required",
                "Please select a product first."
            )
            return

        values = self.products_tree.item(
            selected[0],
            "values"
        )

        try:

            product = services.get_product_by_id(
                int(values[1])
            )

            if product is None:
                raise ValueError("Product not found.")

            self.product_form(product)

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error)
            )

    def delete_selected_product(self):
        selected = self.products_tree.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Please select a product first.")
            return

        values = self.products_tree.item(selected[0], "values")
        product_id, product_name = int(values[1]), values[2]

        if not messagebox.askyesno(
            "Delete Product",
            f"Delete {product_name}?"
        ):
            return

        try:
            if not services.delete_product(product_id):
                raise ValueError("Product not found.")
            self.load_products()
            messagebox.showinfo("Success", "Product deleted successfully.")
        except Exception as error:
            messagebox.showerror("Delete Error", str(error))


    def get_product_options(self):

        products = services.get_all_products()

        options = {
            f'{product["name"]} (No: {serial})': product["id"]
            for serial, product in enumerate(products, start=1)
        }

        return products, options


    def show_stock_in(self):

        content = self.build_layout("Stock In")

        self.create_title(content, "Add Stock")

        form = tk.Frame(
            content,
            bg="white",
            padx=35,
            pady=30
        )

        form.pack(
            anchor="n",
            fill="x",
            padx=30,
            pady=15
        )

        products, options = self.get_product_options()

        if not products:

            tk.Label(
                form,
                text="No products available. Add a product first.",
                bg="white",
                fg=self.colors["danger"],
                font=("Segoe UI", 11)
            ).pack(anchor="w")

            return

        tk.Label(
            form,
            text="Select Product",
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        product_combo = ttk.Combobox(
            form,
            values=list(options.keys()),
            state="readonly",
            font=("Segoe UI", 11)
        )
        product_combo.pack(fill="x", pady=(5, 15), ipady=5)
        product_combo.current(0)

        tk.Label(
            form,
            text="Quantity to Add",
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        quantity_entry = ttk.Entry(form, font=("Segoe UI", 11))
        quantity_entry.pack(fill="x", pady=(5, 15), ipady=5)

        tk.Label(
            form,
            text="Note (Optional)",
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        note_entry = ttk.Entry(form, font=("Segoe UI", 11))
        note_entry.pack(fill="x", pady=(5, 20), ipady=5)

        def submit_stock():

            try:

                selected_product = product_combo.get()

                if selected_product not in options:
                    raise ValueError("Please select a product.")

                product_id = options[selected_product]
                quantity = int(quantity_entry.get())
                note = note_entry.get().strip()

                services.stock_in(
                    product_id,
                    quantity,
                    self.current_user["id"],
                    note
                )

                messagebox.showinfo(
                    "Success",
                    "Stock added successfully."
                )

                self.show_stock_in()

            except Exception as error:

                messagebox.showerror(
                    "Stock In Error",
                    str(error)
                )

        self.create_button(
            form,
            "Add Stock",
            submit_stock,
            self.colors["success"]
        ).pack(fill="x")


    def show_sale(self):

        content = self.build_layout("Sales")

        self.create_title(content, "Record a Sale")

        form = tk.Frame(
            content,
            bg="white",
            padx=35,
            pady=30
        )

        form.pack(
            anchor="n",
            fill="x",
            padx=30,
            pady=15
        )

        products, options = self.get_product_options()

        if not products:

            tk.Label(
                form,
                text="No products available. Add a product first.",
                bg="white",
                fg=self.colors["danger"],
                font=("Segoe UI", 11)
            ).pack(anchor="w")

            return

        tk.Label(
            form,
            text="Select Product",
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        product_combo = ttk.Combobox(
            form,
            values=list(options.keys()),
            state="readonly",
            font=("Segoe UI", 11)
        )
        product_combo.pack(fill="x", pady=(5, 15), ipady=5)
        product_combo.current(0)

        tk.Label(
            form,
            text="Quantity to Sell",
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        quantity_entry = ttk.Entry(form, font=("Segoe UI", 11))
        quantity_entry.pack(fill="x", pady=(5, 15), ipady=5)

        tk.Label(
            form,
            text="Note (Optional)",
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        note_entry = ttk.Entry(form, font=("Segoe UI", 11))
        note_entry.pack(fill="x", pady=(5, 20), ipady=5)

        def submit_sale():

            try:

                selected_product = product_combo.get()

                if selected_product not in options:
                    raise ValueError("Please select a product.")

                product_id = options[selected_product]
                quantity = int(quantity_entry.get())
                note = note_entry.get().strip()

                services.sell_product(
                    product_id,
                    quantity,
                    self.current_user["id"],
                    note
                )

                messagebox.showinfo(
                    "Success",
                    "Sale recorded successfully."
                )

                self.show_sale()

            except Exception as error:

                messagebox.showerror(
                    "Sale Error",
                    str(error)
                )

        self.create_button(
            form,
            "Confirm Sale",
            submit_sale,
            self.colors["success"]
        ).pack(fill="x")


    def show_reports(self):

        content = self.build_layout("Reports")
        self.create_title(content, "Stock Transactions Report")

        toolbar = tk.Frame(
            content,
            bg=self.colors["background"]
        )
        toolbar.pack(fill="x", padx=25, pady=8)

        self.create_button(
            toolbar,
            "Export CSV",
            self.export_report,
            self.colors["success"]
        ).pack(side="right")

        table_frame = tk.Frame(content, bg="white")
        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        columns = (
            "id",
            "product",
            "user",
            "type",
            "quantity",
            "price",
            "total_price",
            "date",
            "note"
        )

        self.reports_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "id": "ID",
            "product": "Product",
            "user": "User",
            "type": "Type",
            "quantity": "Quantity",
            "price": "Unit Price",
            "total_price": "Total Price",
            "date": "Date",
            "note": "Note"
        }

        for column, heading in headings.items():
            self.reports_tree.heading(column, text=heading)
            self.reports_tree.column(
                column,
                width=120,
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.reports_tree.yview
        )
        self.reports_tree.configure(yscrollcommand=scrollbar.set)

        self.reports_tree.pack(
            side="left",
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )
        scrollbar.pack(side="right", fill="y")

        try:
            transactions = services.get_transactions()

            for transaction in transactions:
                self.reports_tree.insert(
                    "",
                    "end",
                    values=(
                        transaction["id"],
                        transaction["product_name"],
                        transaction["username"],
                        transaction["transaction_type"],
                        transaction["quantity"],
                        transaction["unit_price"],
                        transaction["quantity"] * transaction["unit_price"],
                        transaction["transaction_date"],
                        transaction["note"]
                    )
                )

        except Exception as error:
            messagebox.showerror(
                "Reports Error",
                str(error)
            )

    def export_report(self):

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            title="Save Transactions Report"
        )

        if not file_path:
            return

        try:

            services.export_transactions_csv(file_path)

            messagebox.showinfo(
                "Export Successful",
                "Report exported successfully."
            )

        except Exception as error:

            messagebox.showerror(
                "Export Error",
                str(error)
            )

