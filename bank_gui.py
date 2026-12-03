import json
import os
import random
import string
import tkinter as tk
from tkinter import ttk, messagebox


# ----------------------------------------------------------------------
# Backend (same data.json format as your original code)
# ----------------------------------------------------------------------
class Bank:
    database = "data.json"
    data = []

    if os.path.exists(database):
        try:
            with open(database, "r") as fs:
                data = json.loads(fs.read())
        except Exception as err:
            print(f"An error occurred: {err}")

    @classmethod
    def update(cls):
        with open(cls.database, "w") as fs:
            fs.write(json.dumps(cls.data, indent=2))

    @staticmethod
    def generate_account_no():
        digits = random.choices(string.digits, k=3)
        alpha = random.choices(string.ascii_letters, k=2)
        special = random.choices("!@#$%^&*()", k=2)
        acc = digits + alpha + special
        random.shuffle(acc)
        return "".join(acc)

    @classmethod
    def find_user(cls, account_no, pin):
        """Return the matching user dict, or None."""
        for u in cls.data:
            if u["accountNo."] == account_no and u["pin"] == pin:
                return u
        return None


# ----------------------------------------------------------------------
# GUI
# ----------------------------------------------------------------------
class BankApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bank Management System")
        self.geometry("520x560")
        self.minsize(480, 520)

        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"))
        style.configure("TLabel", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=6)
        style.configure("TNotebook.Tab", font=("Segoe UI", 9, "bold"), padding=(8, 4))

        ttk.Label(self, text="🏦 Bank Management System", style="Title.TLabel").pack(pady=(12, 6))

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.build_create_tab(nb)
        self.build_deposit_tab(nb)
        self.build_withdraw_tab(nb)
        self.build_details_tab(nb)
        self.build_update_tab(nb)
        self.build_delete_tab(nb)

    # ---------- helpers ----------
    def make_form(self, parent, fields, show_pin_keys=("pin", "new_pin")):
        """Build label+entry rows. Returns dict of {key: Entry}."""
        entries = {}
        frame = ttk.Frame(parent, padding=20)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(1, weight=1)
        for row, (key, label) in enumerate(fields):
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w", pady=6, padx=(0, 10))
            e = ttk.Entry(frame, show="*" if key in show_pin_keys else "")
            e.grid(row=row, column=1, sticky="ew", pady=6)
            entries[key] = e
        return frame, entries, len(fields)

    @staticmethod
    def clear(entries):
        for e in entries.values():
            e.delete(0, tk.END)

    def authenticate(self, entries):
        acc = entries["acc"].get().strip()
        pin_txt = entries["pin"].get().strip()
        if not acc or not pin_txt:
            messagebox.showwarning("Missing info", "Enter account number and PIN.")
            return None
        if not pin_txt.isdigit():
            messagebox.showerror("Invalid PIN", "PIN must be numeric.")
            return None
        user = Bank.find_user(acc, int(pin_txt))
        if user is None:
            messagebox.showerror("Error", "No such user exists.")
        return user

    # ---------- Create account ----------
    def build_create_tab(self, nb):
        tab = ttk.Frame(nb)
        nb.add(tab, text="Create")
        fields = [
            ("name", "Name"),
            ("age", "Age"),
            ("contact", "Contact"),
            ("email", "Email ID"),
            ("pin", "4-digit PIN"),
        ]
        frame, self.c_entries, n = self.make_form(tab, fields)
        ttk.Button(frame, text="Create Account", command=self.create_account).grid(
            row=n, column=0, columnspan=2, pady=16, sticky="ew")

    def create_account(self):
        e = self.c_entries
        name = e["name"].get().strip()
        age = e["age"].get().strip()
        contact = e["contact"].get().strip()
        email = e["email"].get().strip()
        pin = e["pin"].get().strip()

        if not all([name, age, contact, email, pin]):
            messagebox.showwarning("Missing info", "Please fill in all fields.")
            return
        if not age.isdigit() or not contact.isdigit() or not pin.isdigit():
            messagebox.showerror("Invalid input", "Age, contact and PIN must be numbers.")
            return
        if int(age) < 18:
            messagebox.showerror("Not allowed", "You must be at least 18 to open an account.")
            return
        if len(pin) != 4:
            messagebox.showerror("Invalid PIN", "PIN must be exactly 4 digits.")
            return

        existing = {u["accountNo."] for u in Bank.data}
        acc = Bank.generate_account_no()
        while acc in existing:
            acc = Bank.generate_account_no()

        info = {
            "name": name,
            "age": int(age),
            "contact": int(contact),
            "email": email,
            "pin": int(pin),
            "accountNo.": acc,
            "balance": 0,
        }
        Bank.data.append(info)
        Bank.update()

        messagebox.showinfo(
            "Account Created",
            f"Bank account created successfully!\n\nAccount No.: {acc}\n\n"
            "Please note it down - you need it for every transaction.")
        self.clear(e)

    # ---------- Deposit ----------
    def build_deposit_tab(self, nb):
        tab = ttk.Frame(nb)
        nb.add(tab, text="Deposit")
        fields = [("acc", "Account No."), ("pin", "4-digit PIN"), ("amount", "Amount")]
        frame, self.d_entries, n = self.make_form(tab, fields)
        ttk.Button(frame, text="Deposit", command=self.deposit).grid(
            row=n, column=0, columnspan=2, pady=16, sticky="ew")

    def deposit(self):
        user = self.authenticate(self.d_entries)
        if not user:
            return
        amt_txt = self.d_entries["amount"].get().strip()
        if not amt_txt.isdigit():
            messagebox.showerror("Invalid amount", "Enter a valid positive amount.")
            return
        amount = int(amt_txt)
        if amount <= 0 or amount > 10000:
            messagebox.showerror("Invalid amount", "You can deposit between 1 and 10000 at a time.")
            return
        user["balance"] += amount
        Bank.update()
        messagebox.showinfo("Success", f"Money deposited successfully.\nNew balance: {user['balance']}")
        self.clear(self.d_entries)

    # ---------- Withdraw ----------
    def build_withdraw_tab(self, nb):
        tab = ttk.Frame(nb)
        nb.add(tab, text="Withdraw")
        fields = [("acc", "Account No."), ("pin", "4-digit PIN"), ("amount", "Amount")]
        frame, self.w_entries, n = self.make_form(tab, fields)
        ttk.Button(frame, text="Withdraw", command=self.withdraw).grid(
            row=n, column=0, columnspan=2, pady=16, sticky="ew")

    def withdraw(self):
        user = self.authenticate(self.w_entries)
        if not user:
            return
        amt_txt = self.w_entries["amount"].get().strip()
        if not amt_txt.isdigit() or int(amt_txt) <= 0:
            messagebox.showerror("Invalid amount", "Enter a valid positive amount.")
            return
        amount = int(amt_txt)
        if user["balance"] < amount:
            messagebox.showerror("Insufficient funds", "You don't have enough balance.")
            return
        user["balance"] -= amount
        Bank.update()
        messagebox.showinfo("Success", f"Money withdrawn successfully.\nNew balance: {user['balance']}")
        self.clear(self.w_entries)

    # ---------- Show details ----------
    def build_details_tab(self, nb):
        tab = ttk.Frame(nb)
        nb.add(tab, text="Details")
        fields = [("acc", "Account No."), ("pin", "4-digit PIN")]
        frame, self.s_entries, n = self.make_form(tab, fields)
        ttk.Button(frame, text="Show Details", command=self.show_details).grid(
            row=n, column=0, columnspan=2, pady=12, sticky="ew")
        self.details_box = tk.Text(frame, height=9, state="disabled", font=("Consolas", 10),
                                   relief="flat", bg="#f3f3f3")
        self.details_box.grid(row=n + 1, column=0, columnspan=2, sticky="ew", pady=4)

    def show_details(self):
        user = self.authenticate(self.s_entries)
        if not user:
            return
        self.details_box.config(state="normal")
        self.details_box.delete("1.0", tk.END)
        for k, v in user.items():
            if k == "pin":
                v = "****"
            self.details_box.insert(tk.END, f"{k:<12} -> {v}\n")
        self.details_box.config(state="disabled")

    # ---------- Update details ----------
    def build_update_tab(self, nb):
        tab = ttk.Frame(nb)
        nb.add(tab, text="Update")
        fields = [
            ("acc", "Account No."),
            ("pin", "Current PIN"),
            ("name", "New Name"),
            ("new_pin", "New PIN"),
            ("age", "New Age"),
            ("email", "New Email"),
            ("contact", "New Contact"),
        ]
        frame, self.u_entries, n = self.make_form(tab, fields)
        ttk.Label(frame, text="Leave a field empty if there is no change.\n"
                              "Account number and balance cannot be updated.",
                  foreground="#666").grid(row=n, column=0, columnspan=2, pady=(6, 0))
        ttk.Button(frame, text="Update Details", command=self.update_details).grid(
            row=n + 1, column=0, columnspan=2, pady=14, sticky="ew")

    def update_details(self):
        e = self.u_entries
        user = self.authenticate(e)
        if not user:
            return

        name = e["name"].get().strip()
        new_pin = e["new_pin"].get().strip()
        age = e["age"].get().strip()
        email = e["email"].get().strip()
        contact = e["contact"].get().strip()

        if new_pin and (not new_pin.isdigit() or len(new_pin) != 4):
            messagebox.showerror("Invalid PIN", "New PIN must be exactly 4 digits.")
            return
        if age and (not age.isdigit() or int(age) < 18):
            messagebox.showerror("Invalid age", "Age must be a number, 18 or above.")
            return
        if contact and not contact.isdigit():
            messagebox.showerror("Invalid contact", "Contact must be numeric.")
            return

        if name:
            user["name"] = name
        if new_pin:
            user["pin"] = int(new_pin)
        if age:
            user["age"] = int(age)
        if email:
            user["email"] = email
        if contact:
            user["contact"] = int(contact)

        Bank.update()
        messagebox.showinfo("Success", "Details updated successfully.")
        self.clear(e)

    # ---------- Delete ----------
    def build_delete_tab(self, nb):
        tab = ttk.Frame(nb)
        nb.add(tab, text="Delete")
        fields = [("acc", "Account No."), ("pin", "4-digit PIN")]
        frame, self.x_entries, n = self.make_form(tab, fields)
        ttk.Button(frame, text="Delete Account", command=self.delete_user).grid(
            row=n, column=0, columnspan=2, pady=16, sticky="ew")

    def delete_user(self):
        user = self.authenticate(self.x_entries)
        if not user:
            return
        if messagebox.askyesno("Confirm", "Do you really want to delete your account?"):
            Bank.data.remove(user)
            Bank.update()
            messagebox.showinfo("Deleted", "User deleted successfully.")
            self.clear(self.x_entries)


if __name__ == "__main__":
    BankApp().mainloop()