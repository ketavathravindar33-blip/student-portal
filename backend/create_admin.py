
from database import get_connection
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
import getpass


print("\n1. Create Admin Account")
print("2. Change Admin Password")

choice = input("\nEnter your choice: ")

conn = None

try:
    conn = get_connection()
    cursor = conn.cursor()

    # -------------------------
    # CREATE ADMIN
    # -------------------------

    if choice == "1":

        username = input("Admin username: ")
        email = input("Admin email: ")
        password = getpass.getpass("Admin password: ")

        if len(password) < 12:
            raise ValueError(
                "Password must have at least 12 characters"
            )

        password_hash = generate_password_hash(password)

        cursor.execute(
            """
            INSERT INTO Users
            (username, email, password_hash, role)
            VALUES (?, ?, ?, 'admin')
            """,
            (username, email, password_hash)
        )

        conn.commit()

        print("Admin account created successfully!")

    # -------------------------
    # CHANGE ADMIN PASSWORD
    # -------------------------

    elif choice == "2":

        email = input("Enter admin email: ")

        cursor.execute(
            """
            SELECT user_id, password_hash
            FROM Users
            WHERE email = ? AND role = 'admin'
            """,
            (email,)
        )

        admin = cursor.fetchone()

        if admin is None:
            raise ValueError("Admin account not found!")

        current_password = getpass.getpass(
            "Enter current password: "
        )

        if not check_password_hash(
            admin.password_hash,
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

        cursor.execute(
            """
            UPDATE Users
            SET password_hash = ?
            WHERE user_id = ? AND role = 'admin'
            """,
            (new_password_hash, admin.user_id)
        )

        conn.commit()

        print("Admin password changed successfully!")

    else:
        print("Invalid choice!")

except Exception as e:

    if conn:
        conn.rollback()

    print("Error:", e)

finally:

    if conn:
        conn.close()