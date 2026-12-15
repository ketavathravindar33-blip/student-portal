from database import get_supabase_client
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
import getpass


print("\n1. Create Admin Account")
print("2. Change Admin Password")

choice = input("\nEnter your choice: ")

try:
    supabase = get_supabase_client()

    # -------------------------
    # CREATE ADMIN
    # -------------------------

    if choice == "1":

        username = input("Admin username: ").strip()
        email = input("Admin email: ").strip().lower()
        password = getpass.getpass("Admin password: ")

        if not username or not email:
            raise ValueError("Username and email are required!")

        if len(password) < 12:
            raise ValueError(
                "Password must have at least 12 characters"
            )

        # Check whether email already exists
        existing_admin = (
            supabase.table("users")
            .select("user_id")
            .eq("email", email)
            .execute()
        )

        if existing_admin.data:
            raise ValueError("This email is already registered!")

        password_hash = generate_password_hash(password)

        supabase.table("users").insert({
            "username": username,
            "email": email,
            "password_hash": password_hash,
            "role": "admin"
        }).execute()

        print("\nAdmin account created successfully!")

    # -------------------------
    # CHANGE ADMIN PASSWORD
    # -------------------------

    elif choice == "2":

        email = input("Enter admin email: ").strip().lower()

        response = (
            supabase.table("users")
            .select("user_id, password_hash")
            .eq("email", email)
            .eq("role", "admin")
            .execute()
        )

        if not response.data:
            raise ValueError("Admin account not found!")

        admin = response.data[0]

        current_password = getpass.getpass(
            "Enter current password: "
        )

        if not check_password_hash(
            admin["password_hash"],
            current_password
        ):
            raise ValueError("Current password is incorrect!")

        new_password = getpass.getpass(
            "Enter new password: "
        )

        confirm_password = getpass.getpass(
            "Confirm new password: "
        )

        if len(new_password) < 12:
            raise ValueError(
                "New password must have at least 12 characters"
            )

        if new_password != confirm_password:
            raise ValueError("New passwords do not match!")

        if new_password == current_password:
            raise ValueError(
                "New password must be different from current password"
            )

        new_password_hash = generate_password_hash(new_password)

        supabase.table("users").update({
            "password_hash": new_password_hash
        }).eq(
            "user_id", admin["user_id"]
        ).eq(
            "role", "admin"
        ).execute()

        print("\nAdmin password changed successfully!")

    else:
        print("\nInvalid choice!")

except Exception as e:
    print("\nError:", e)