from datetime import UTC, datetime

from app.database import audit_events, client, users


def main():
    try:
        email = input("Enter the registered user's email: ").strip().lower()

        user = users.find_one({"email": email})

        if not user:
            print("Error: User not found.")
            return

        if not user.get("is_active", False):
            print("Error: Cannot promote an inactive user.")
            return

        print(f"\nUser: {user['full_name']}")
        print(f"Email: {user['email']}")
        print(f"Current role: {user['role']}")

        if user["role"] == "coordinator":
            print("This user is already a coordinator.")
            return

        if user["role"] == "administrator":
            print("This user is already an administrator.")
            return

        confirmation = input(
            "\nType PROMOTE to assign the coordinator role: "
        )

        if confirmation != "PROMOTE":
            print("Operation cancelled.")
            return

        result = users.update_one(
            {
                "_id": user["_id"],
                "role": user["role"],
            },
            {
                "$set": {"role": "coordinator"}
            },
        )

        if result.modified_count != 1:
            print("Role update failed. Please check the user's current role.")
            return

        audit_events.insert_one({
            "event": "user_role_updated",
            "target_user_id": str(user["_id"]),
            "old_role": user["role"],
            "new_role": "coordinator",
            "created_at": datetime.now(UTC),
            "source": "administrative_cli",
        })

        print("\nSuccess! User promoted to coordinator.")

    finally:
        client.close()


if __name__ == "__main__":
    main()
