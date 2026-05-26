from typing import List
from sqlmodel import Session

from app.models import StockMovement
from app.data_access.dao import (
    ProductDAO,
    UserDAO,
    StockMovementDAO,
    StorageLocationDAO,
    CategoryDAO,
)


class MovementService:

    def __init__(
        self,
        product_dao: ProductDAO,
        user_dao: UserDAO,
        movement_dao: StockMovementDAO,
        location_dao: StorageLocationDAO,
        category_dao: CategoryDAO | None = None,
    ):
        self.product_dao = product_dao
        self.user_dao = user_dao
        self.movement_dao = movement_dao
        self.location_dao = location_dao
        self.category_dao = category_dao

    def create_movement(self, session: Session, movement_data: dict) -> StockMovement:
        product = self.product_dao.get(session, movement_data["product_id"])
        if not product:
            raise ValueError("Product not found")

        user = self.user_dao.get(session, movement_data["user_id"])
        if not user:
            raise ValueError("User not found")

        movement = StockMovement(**movement_data)
        return self.movement_dao.create(session, movement)

    def get_movement(self, session: Session, movement_id: int) -> StockMovement:
        movement = self.movement_dao.get(session, movement_id)
        if not movement:
            raise ValueError("Movement not found")
        return movement

    def get_all_movements(self, session: Session) -> List[StockMovement]:
        return self.movement_dao.get_all(session)

    def get_product_history(self, session: Session, product_id: int) -> List[StockMovement]:
        product = self.product_dao.get(session, product_id)
        if not product:
            raise ValueError("Product not found")
        return self.movement_dao.get_by_product(session, product_id)

    def get_movement_rows(self, session: Session) -> list[dict]:
        movements = self.get_all_movements(session)

        rows: list[dict] = []

        for movement in sorted(
            movements,
            key=lambda item: item.timestamp,
            reverse=True,
        ):
            product = self.product_dao.get(session, movement.product_id)
            user = self.user_dao.get(session, movement.user_id)

            category = None
            if product and self.category_dao:
                category = self.category_dao.get(session, product.category_id)

            rows.append(
                {
                    "movement_id": movement.movement_id,
                    "product_id": movement.product_id,
                    "product": product.name if product else "-",
                    "category_id": product.category_id if product else None,
                    "category": category.name if category else "-",
                    "user_id": movement.user_id,
                    "user": user.name if user else "-",
                    "quantity": movement.quantity,
                    "note": movement.note or "",
                    "timestamp": movement.timestamp.strftime("%Y-%m-%d %H:%M"),
                }
            )

        return rows

    def get_movement_statistics(self, rows: list[dict]) -> dict:
        return {
            "total_movements": len(rows),
            "total_quantity": sum(int(row["quantity"]) for row in rows),
            "product_count": len({row["product_id"] for row in rows}),
            "user_count": len({row["user_id"] for row in rows}),
        }

    def filter_movement_rows(
        self,
        rows: list[dict],
        search_text: str,
        selected_category: str,
    ) -> list[dict]:
        text = search_text.strip().lower()

        filtered: list[dict] = []

        for row in rows:
            if (
                selected_category != "all"
                and str(row["category_id"]) != str(selected_category)
            ):
                continue

            if text:
                haystack = " ".join(
                    [
                        str(row.get("movement_id", "")),
                        str(row.get("product", "")),
                        str(row.get("category", "")),
                        str(row.get("user", "")),
                        str(row.get("note", "")),
                        str(row.get("timestamp", "")),
                    ]
                ).lower()

                if text not in haystack:
                    continue

            filtered.append(row)

        return filtered

    def move_product(
        self,
        session: Session,
        product_id: int,
        user_id: int,
        from_location_id: int,
        to_location_id: int,
        quantity: int,
    ) -> StockMovement:
        if from_location_id == to_location_id:
            raise ValueError("Source and target locations must be different")

        if quantity <= 0:
            raise ValueError("Quantity must be greater than 0")

        product = self.product_dao.get(session, product_id)
        if not product:
            raise ValueError("Product not found")

        if getattr(product, "storage_location_id", None) != from_location_id:
            raise ValueError("Product is not located at the source location")

        if product.quantity < quantity:
            raise ValueError("Not enough stock at the source location")

        from_location = self.location_dao.get(session, from_location_id)
        if not from_location:
            raise ValueError("Source location not found")

        to_location = self.location_dao.get(session, to_location_id)
        if not to_location:
            raise ValueError("Target location not found")

        product.storage_location_id = to_location_id
        session.add(product)

        movement_data = {
            "product_id": product_id,
            "user_id": user_id,
            "quantity": quantity,
            "movement_type": "move",
            "note": (
                f"Moved from location "
                f"{from_location_id} "
                f"to location "
                f"{to_location_id}"
            ),
        }

        return self.create_movement(session, movement_data)

    def update_movement(
        self,
        session: Session,
        movement_id: int,
        update_data: dict,
    ) -> StockMovement:
        movement = self.movement_dao.get(session, movement_id)
        if not movement:
            raise ValueError("Movement not found")

        if "product_id" in update_data:
            product = self.product_dao.get(session, update_data["product_id"])
            if not product:
                raise ValueError("Product not found")

        if "user_id" in update_data:
            user = self.user_dao.get(session, update_data["user_id"])
            if not user:
                raise ValueError("User not found")

        updated = self.movement_dao.update(session, movement_id, update_data)

        if not updated:
            raise ValueError("Update failed")

        return updated

    def delete_movement(self, session: Session, movement_id: int) -> bool:
        result = self.movement_dao.delete(session, movement_id)
        if not result:
            raise ValueError("Movement not found")
        return result

    def get_movements_by_user(
        self,
        session: Session,
        user_id: int,
    ) -> List[StockMovement]:
        all_movements = self.movement_dao.get_all(session)
        return [m for m in all_movements if m.user_id == user_id]

    def get_movements_by_date(self, session: Session, date) -> List[StockMovement]:
        all_movements = self.movement_dao.get_all(session)
        return [m for m in all_movements if m.timestamp.date() == date]