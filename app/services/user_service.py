from collections import Counter
from typing import Optional

import bcrypt
from sqlmodel import Session

from app.data_access.dao import (
    StockMovementDAO,
    UserDAO,
)
from app.models import User


class UserService:
    def __init__(
        self,
        user_dao: UserDAO,
        movement_dao: StockMovementDAO | None = None,
    ):
        self.user_dao = user_dao
        self.movement_dao = movement_dao

    def _hash_password(
        self,
        password: str,
    ) -> str:
        hashed_password = bcrypt.hashpw(
            password.encode(),
            bcrypt.gensalt(),
        )
        return hashed_password.decode()

    def _verify_password(
        self,
        password: str,
        password_hash: str,
    ) -> bool:
        return bcrypt.checkpw(
            password.encode(),
            password_hash.encode(),
        )

    def get_user(
        self,
        session: Session,
        user_id: int,
    ) -> User:
        user = self.user_dao.get(
            session,
            user_id,
        )

        if not user:
            raise ValueError("User not found")

        return user

    def create_user(
        self,
        session: Session,
        name: str,
        password: str,
        role: str,
    ) -> User:
        name = str(name or "").strip()
        password = str(password or "").strip()

        if not name:
            raise ValueError("Please enter a username.")

        if not password:
            raise ValueError("Please enter a password.")

        existing_users = self.user_dao.get_all(session)

        if any(
            user.name.lower() == name.lower()
            for user in existing_users
        ):
            raise ValueError("Username already exists")

        password_hash = self._hash_password(password)

        user = User(
            name=name,
            role=role,
            password_hash=password_hash,
        )

        session.add(user)
        session.commit()
        session.refresh(user)

        return user

    def update_user(
        self,
        session: Session,
        user_id: int,
        data: dict,
    ) -> User:
        user = self.user_dao.update(
            session,
            user_id,
            data,
        )

        if not user:
            raise ValueError(
                "User not found or update failed"
            )

        return user

    def reset_password(
        self,
        session: Session,
        user_id: int,
        new_password: str,
    ) -> User:
        new_password = str(
            new_password or ""
        ).strip()

        if not new_password:
            raise ValueError(
                "Please enter a new password."
            )

        password_hash = self._hash_password(new_password)

        return self.update_user(
            session,
            user_id,
            {
                "password_hash": password_hash,
            },
        )

    def delete_user(
        self,
        session: Session,
        user_id: int,
    ) -> bool:
        result = self.user_dao.delete(
            session,
            user_id,
        )

        if not result:
            raise ValueError("User not found")

        return result

    def login(
        self,
        session: Session,
        name: str,
        password: str,
    ) -> Optional[User]:
        name = str(name or "").strip()
        password = str(password or "").strip()

        users = self.user_dao.get_all(session)

        user = next(
            (
                u for u in users
                if u.name.lower() == name.lower()
            ),
            None,
        )

        if not user:
            raise ValueError("User not found")

        if not user.password_hash:
            raise ValueError(
                "User has no password set"
            )

        if not self._verify_password(
            password,
            user.password_hash,
        ):
            raise ValueError(
                "Incorrect password"
            )

        user.is_online = True

        session.add(user)
        session.commit()
        session.refresh(user)

        return user

    def logout(
        self,
        session: Session,
        user_id: int,
    ) -> None:
        user = self.user_dao.get(
            session,
            user_id,
        )

        if not user:
            return

        user.is_online = False

        session.add(user)
        session.commit()

    def get_all_users(
        self,
        session: Session,
    ) -> list[User]:
        return self.user_dao.get_all(session)

    def change_role(
        self,
        session: Session,
        user_id: int,
        new_role: str,
    ) -> User:
        allowed_roles = {
            "admin",
            "staff",
            "manager",
        }

        if new_role not in allowed_roles:
            raise ValueError(
                f"Role '{new_role}' is not allowed"
            )

        user = self.user_dao.get(
            session,
            user_id,
        )

        if not user:
            raise ValueError("User not found")

        user.role = new_role

        session.add(user)
        session.commit()
        session.refresh(user)

        return user

    def get_user_overview(
        self,
        session: Session,
    ) -> dict:
        if self.movement_dao is None:
            raise ValueError(
                "Movement DAO is required "
                "to load user overview"
            )

        users = self.user_dao.get_all(session)
        movements = self.movement_dao.get_all(session)

        movement_count = Counter(
            movement.user_id
            for movement in movements
        )

        rows = []

        for user in users:
            movements_total = movement_count.get(
                user.user_id,
                0,
            )

            rows.append({
                "user_id": user.user_id,
                "name": user.name,
                "role": user.role,
                "movements": movements_total,
                "status": (
                    "Online"
                    if user.is_online
                    else "Offline"
                ),
            })

        admin_count = len([
            row for row in rows
            if row["role"] == "admin"
        ])

        staff_count = len([
            row for row in rows
            if row["role"] == "staff"
        ])

        active_count = len([
            row for row in rows
            if row["status"] == "Online"
        ])

        inactive_count = len([
            row for row in rows
            if row["status"] == "Offline"
        ])

        users_without_movements = len([
            row for row in rows
            if row["movements"] == 0
        ])

        total_movements = sum(
            row["movements"]
            for row in rows
        )

        most_active_user = max(
            rows,
            key=lambda row: row["movements"],
            default=None,
        )

        return {
            "total_users": len(rows),
            "admin_count": admin_count,
            "staff_count": staff_count,
            "active_count": active_count,
            "inactive_count": inactive_count,
            "users_without_movements": users_without_movements,
            "total_movements": total_movements,
            "most_active_user": most_active_user,
            "rows": rows,
        }

    def filter_user_rows(
        self,
        rows: list[dict],
        role_filter: str = "All Roles",
        status_filter: str = "All Statuses",
    ) -> list[dict]:
        filtered = rows.copy()

        if role_filter != "All Roles":
            filtered = [
                row for row in filtered
                if row["role"] == role_filter
            ]

        if status_filter != "All Statuses":
            filtered = [
                row for row in filtered
                if row["status"] == status_filter
            ]

        return filtered