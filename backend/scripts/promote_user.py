from datetime import UTC, datetime

from app.database import audit_events, client, users
from app.roles import WORKFLOW_ROLES


def main():
    try:
        email = input("Enter the registered user's email: ").strip().lower()

        if not email:
            print("Error: Email cannot be empty.")
            return

        user = users.find_one({"email": email})

        if not user:
            print("Error: User not found.")
            return

        if not user.get("is_active", False):
            print("Error: Cannot assign a role to an inactive user.")
            return

        current_role = user.get("role", "unknown")

        print(f"\nUser: {user['full_name']}")
        print(f"Email: {user['email']}")
        print(f"Current role: {current_role}")

        roles = sorted(WORKFLOW_ROLES)

        print("\nAvailable workflow roles:")

        for index, role in enumerate(roles, start=1):
            print(f"{index}. {role}")

        selection = input("\nSelect the new role number: ").strip()

        try:
            selected_index = int(selection) - 1
            new_role = roles[selected_index]
        except (ValueError, IndexError):
            print("Error: Invalid role selection.")
            return

        if new_role == current_role:
            print("The user already has this role. No changes made.")
            return

        print(f"\nRole change: {current_role} -> {new_role}")

        if current_role == "administrator" or new_role == "administrator":
            confirmation = input(
                "\nAdministrator privileges are involved. "
                "Type CONFIRM ADMINISTRATOR CHANGE: "
            )

            if confirmation != "CONFIRM ADMINISTRATOR CHANGE":
                print("Operation cancelled.")
                return

        confirmation = input(
            f"\nType ASSIGN {new_role} to confirm: "
        )

        if confirmation != f"ASSIGN {new_role}":
            print("Operation cancelled.")
            return

        result = users.update_one(
            {
                "_id": user["_id"],
                "role": current_role,
                "is_active": True,
            },
            {
                "$set": {"role": new_role}
            },
        )

        if result.modified_count != 1:
            print(
                "Role update failed. The user's account or role "
                "may have changed. Please check again."
            )
            return

        audit_events.insert_one({
            "event": "user_role_updated",
            "target_user_id": str(user["_id"]),
            "old_role": current_role,
            "new_role": new_role,
            "created_at": datetime.now(UTC),
            "source": "administrative_cli",
        })

        print("\nSuccess! User role updated.")
        print(f"Previous role: {current_role}")
        print(f"New role: {new_role}")

    finally:
        client.close()


if __name__ == "__main__":
    main()
