import json
import os
import random
import string

import streamlit as st

# ----------------------------------------------------------------------
# Page setup + styling
# ----------------------------------------------------------------------
st.set_page_config(page_title="Bank Management System", page_icon="🏦", layout="centered")

st.markdown(
    """
    <style>
    .hero {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 50%, #6a11cb 100%);
        padding: 28px 24px; border-radius: 16px; color: white; margin-bottom: 24px;
        box-shadow: 0 8px 24px rgba(42, 82, 152, 0.35);
    }
    .hero h1 { margin: 0; font-size: 2rem; color: white; }
    .hero p  { margin: 6px 0 0 0; opacity: 0.85; }
    .acc-card {
        background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
        color: white; padding: 22px; border-radius: 16px; margin: 10px 0 18px 0;
        box-shadow: 0 6px 18px rgba(0,0,0,0.3);
    }
    .acc-card .label { font-size: 0.75rem; opacity: 0.65; text-transform: uppercase; letter-spacing: 1px; }
    .acc-card .value { font-size: 1.15rem; font-weight: 600; margin-bottom: 10px; }
    .acc-card .balance { font-size: 2rem; font-weight: 700; color: #7CFC9A; }
    div.stButton > button, div[data-testid="stFormSubmitButton"] > button {
        width: 100%; border-radius: 10px; font-weight: 600; padding: 0.6rem 1rem;
        background: linear-gradient(90deg, #2a5298, #6a11cb); color: white; border: none;
    }
    div.stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {
        filter: brightness(1.1); color: white;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------
# Backend (same data.json format as the original code)
# ----------------------------------------------------------------------
DB = "data.json"


def load_data():
    if os.path.exists(DB):
        try:
            with open(DB, "r") as fs:
                return json.loads(fs.read())
        except Exception:
            return []
    return []


def save_data(data):
    with open(DB, "w") as fs:
        fs.write(json.dumps(data, indent=2))


def generate_account_no(existing):
    while True:
        digits = random.choices(string.digits, k=3)
        alpha = random.choices(string.ascii_letters, k=2)
        special = random.choices("!@#$%^&*()", k=2)
        acc = digits + alpha + special
        random.shuffle(acc)
        acc = "".join(acc)
        if acc not in existing:
            return acc


def find_user(data, acc, pin):
    pin = str(pin).strip()
    if not pin.isdigit():
        return None
    for u in data:
        if u["accountNo."] == acc.strip() and u["pin"] == int(pin):
            return u
    return None


def account_card(user):
    st.markdown(
        f"""
        <div class="acc-card">
            <div class="label">Account Holder</div><div class="value">{user['name']}</div>
            <div class="label">Account No.</div><div class="value">{user['accountNo.']}</div>
            <div class="label">Available Balance</div><div class="balance">₹ {user['balance']:,}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def login_fields(key):
    c1, c2 = st.columns(2)
    acc = c1.text_input("Account Number", key=f"{key}_acc")
    pin = c2.text_input("4-digit PIN", type="password", key=f"{key}_pin", max_chars=4)
    return acc, pin


# ----------------------------------------------------------------------
# Layout
# ----------------------------------------------------------------------
data = load_data()

st.markdown(
    """
    <div class="hero">
        <h1>🏦 Bank Management System</h1>
        <p>Open accounts, move money and manage your details — securely and simply.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Menu")
    choice = st.radio(
        "Choose an action",
        [
            "➕ Create Account",
            "💰 Deposit Money",
            "💸 Withdraw Money",
            "📄 Show Details",
            "✏️ Update Details",
            "🗑️ Delete Account",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    total = sum(u["balance"] for u in data)
    st.metric("Total accounts", len(data))
    st.metric("Total deposits", f"₹ {total:,}")

# ---------------- Create ----------------
if choice == "➕ Create Account":
    st.subheader("Create a new account")
    with st.form("create_form", clear_on_submit=False):
        c1, c2 = st.columns(2)
        name = c1.text_input("Full name")
        age = c2.number_input("Age", min_value=0, max_value=120, value=18, step=1)
        contact = c1.text_input("Contact number")
        email = c2.text_input("Email ID")
        pin = st.text_input("Set a 4-digit PIN", type="password", max_chars=4)
        submit = st.form_submit_button("Create Account")

    if submit:
        if not all([name.strip(), contact.strip(), email.strip(), pin.strip()]):
            st.warning("Please fill in all fields.")
        elif not contact.strip().isdigit():
            st.error("Contact must be numeric.")
        elif "@" not in email:
            st.error("Enter a valid email ID.")
        elif age < 18:
            st.error("Bank account cannot be created: you must be 18 or older.")
        elif not pin.isdigit() or len(pin) != 4:
            st.error("PIN must be exactly 4 digits.")
        else:
            acc = generate_account_no({u["accountNo."] for u in data})
            info = {
                "name": name.strip(),
                "age": int(age),
                "contact": int(contact),
                "email": email.strip(),
                "pin": int(pin),
                "accountNo.": acc,
                "balance": 0,
            }
            data.append(info)
            save_data(data)
            st.success("Bank account created successfully! 🎉")
            st.balloons()
            account_card(info)
            st.info("Please note your account number — you need it for every transaction.")

# ---------------- Deposit ----------------
elif choice == "💰 Deposit Money":
    st.subheader("Deposit money")
    acc, pin = login_fields("dep")
    amount = st.number_input("Amount to deposit (max 10,000)", min_value=0, step=100, key="dep_amt")
    if st.button("Deposit", key="dep_btn"):
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists.")
        elif amount <= 0 or amount > 10000:
            st.error("You can deposit between 1 and 10,000 at a time.")
        else:
            user["balance"] += int(amount)
            save_data(data)
            st.success("Money deposited successfully...")
            account_card(user)

# ---------------- Withdraw ----------------
elif choice == "💸 Withdraw Money":
    st.subheader("Withdraw money")
    acc, pin = login_fields("wd")
    amount = st.number_input("Amount to withdraw", min_value=0, step=100, key="wd_amt")
    if st.button("Withdraw", key="wd_btn"):
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists.")
        elif amount <= 0:
            st.error("Enter a valid amount.")
        elif user["balance"] < amount:
            st.error("Insufficient funds...")
        else:
            user["balance"] -= int(amount)
            save_data(data)
            st.success("Money withdrawn successfully...")
            account_card(user)

# ---------------- Show details ----------------
elif choice == "📄 Show Details":
    st.subheader("Account details")
    acc, pin = login_fields("show")
    if st.button("Show Details", key="show_btn"):
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists.")
        else:
            account_card(user)
            c1, c2 = st.columns(2)
            c1.metric("Age", user["age"])
            c2.metric("Contact", user["contact"])
            st.text_input("Email", user["email"], disabled=True)

# ---------------- Update ----------------
elif choice == "✏️ Update Details":
    st.subheader("Update details")
    st.caption("You cannot update the account number or balance. Leave a field empty for no change.")
    with st.form("update_form"):
        c1, c2 = st.columns(2)
        acc = c1.text_input("Account Number")
        pin = c2.text_input("Current PIN", type="password", max_chars=4)
        st.divider()
        new_name = c1.text_input("New name")
        new_pin = c2.text_input("New PIN", type="password", max_chars=4)
        new_age = c1.text_input("New age")
        new_contact = c2.text_input("New contact")
        new_email = st.text_input("New email")
        submit = st.form_submit_button("Update Details")

    if submit:
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists....")
        elif new_pin and (not new_pin.isdigit() or len(new_pin) != 4):
            st.error("New PIN must be exactly 4 digits.")
        elif new_age and (not new_age.isdigit() or int(new_age) < 18):
            st.error("Age must be a number, 18 or above.")
        elif new_contact and not new_contact.isdigit():
            st.error("Contact must be numeric.")
        else:
            if new_name.strip():
                user["name"] = new_name.strip()
            if new_pin:
                user["pin"] = int(new_pin)
            if new_age:
                user["age"] = int(new_age)
            if new_contact:
                user["contact"] = int(new_contact)
            if new_email.strip():
                user["email"] = new_email.strip()
            save_data(data)
            st.success("Details Updated Successfully")
            account_card(user)

# ---------------- Delete ----------------
elif choice == "🗑️ Delete Account":
    st.subheader("Delete account")
    st.warning("This action cannot be undone.")
    acc, pin = login_fields("del")
    confirm = st.checkbox("I really want to delete my account", key="del_confirm")
    if st.button("Delete Account", key="del_btn"):
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists...")
        elif not confirm:
            st.info("Bypassed — tick the confirmation box to delete.")
        else:
            data.remove(user)
            save_data(data)
            st.success("User deleted successfully")
