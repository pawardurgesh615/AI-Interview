
from getpass import getpass

from database import (
    create_tables,
    create_user,
    authenticate_user
)

create_tables()

print("=== AI Interviewer Authentication Test ===")

username = input("Enter a test username: ")
password = getpass("Enter a test password (minimum 8 characters): ")

try:
    user_id = create_user(username, password)
    print("\nRegistration successful!")

    user = authenticate_user(username, password)

    if user:
        print("Login successful!")
        print("User ID:", user["id"])
        print("Username:", user["username"])
    else:
        print("Login failed!")

    wrong_login = authenticate_user(username, "WrongPassword123")

    print(
        "Wrong password rejected:",
        wrong_login is None
    )

except ValueError as error:
    print("Error:", error)
