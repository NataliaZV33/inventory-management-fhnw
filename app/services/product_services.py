from typing import List
from sqlmodel import Session
from app.models import Product, StockMovement
from app.data_access.dao import ProductDAO, CategoryDAO, StorageLocationDAO


class ProductServices:

    def get_by_category_id(self, session: Session, category_id: int) -> List[Product]:
        """
        Get all products by category ID.
        """
        return self.product_dao.get_by_category_id(session, category_id)

    def __init__(
        self,
        product_dao: ProductDAO,
        category_dao: CategoryDAO,
        location_dao: StorageLocationDAO,
    ):
        self.product_dao = product_dao
        self.category_dao = category_dao
        self.location_dao = location_dao

    def create_product(self, session: Session, product_data: dict, user_id: int = 1) -> Product:
        """
        Create a new product after validating category and location.
        """
        category = self.category_dao.get(session, product_data["category_id"])
        if not category:
            raise ValueError("Category not found")
        location = self.location_dao.get(session, product_data["storage_location_id"])
        if not location:
            raise ValueError("Storage location not found")
        
        try:
            quantity = int(product_data.get("quantity", 0))
            minimum_stock = int(product_data.get("minimum_stock", 0))
        except (TypeError, ValueError):
            raise ValueError("Quantity and minimum stock must contain only numbers")
        
        if quantity < 0:
            raise ValueError("Quantity cannot be negative")

        if minimum_stock < 0:
            raise ValueError("Minimum stock cannot be negative")
        
        product = Product(**product_data)
        created_product = self.product_dao.create(session, product)

        movement = StockMovement(
            product_id=created_product.product_id,
            user_id=user_id,
            quantity=created_product.quantity,
            movement_type="create",
            note="Product created",
        )

        session.add(movement)
        session.commit()

        return created_product

    def get_all_products(self, session: Session) -> List[Product]:
        """
        Get all products from the database.
        """
        return self.product_dao.get_all(session)

    def update_product(
        self, session: Session, product_id: int, data: dict, user_id: int = 1
    ) -> Product:
        old_product = self.product_dao.get(session, product_id)
        if not old_product:
            raise ValueError("Product not found")

        old_quantity = old_product.quantity
        old_location_id = old_product.storage_location_id
        old_category_id = old_product.category_id

        product = self.product_dao.update(session, product_id, data)
        if not product:
            raise ValueError("Product not found")
        
        try:
            quantity = int(data.get("quantity", 0))
            minimum_stock = int(data.get("minimum_stock", 0))
        except (TypeError, ValueError):
            raise ValueError("Quantity and minimum stock must contain only numbers")
        
        if quantity < 0:
            raise ValueError("Quantity cannot be negative")

        if minimum_stock < 0:
            raise ValueError("Minimum stock cannot be negative")

        if "quantity" in data and int(data["quantity"]) != int(old_quantity):
            difference = abs(int(data["quantity"]) - int(old_quantity))

            movement = StockMovement(
                product_id=product.product_id,
                user_id=user_id,
                quantity=difference,
                movement_type="update",
                note=f"Quantity changed from {old_quantity} to {data['quantity']}",
            )
            session.add(movement)
            session.commit()

        elif "storage_location_id" in data and int(data["storage_location_id"]) != int(
            old_location_id
        ):
            old_location = self.location_dao.get(session, old_location_id)
            new_location = self.location_dao.get(session, data["storage_location_id"])
            old_location_name = old_location.name if old_location else old_location_id
            new_location_name = new_location.name if new_location else data["storage_location_id"]

            movement = StockMovement(
                product_id=product.product_id,
                user_id=user_id,
                quantity=product.quantity,
                movement_type="move",
                note=f"Location changed from {old_location_name} to {new_location_name}",
            )
            session.add(movement)
            session.commit()
        elif "category_id" in data and int(data["category_id"]) != int(old_category_id):

            movement = StockMovement(
                product_id=product.product_id,
                user_id=user_id,
                quantity=product.quantity,
                movement_type="category_update",
                note=f"Category changed from {old_category_id} to {data['category_id']}"
            )

            session.add(movement)
            session.commit()
            


        return product

    def delete_product(self, session: Session, product_id: int) -> bool:
        """
        Delete a product by its ID.
        """
        result = self.product_dao.delete(session, product_id)
        if not result:
            raise ValueError("Product not found")
        return result

    def check_availability(self, session: Session, product_id: int) -> bool:
        """
        Check if the product is available (quantity > 0 and status is active).
        """
        product = self.product_dao.get(session, product_id)
        if not product:
            raise ValueError("Product not found")
        return product.quantity > 0 and product.status == "active"
    
    def build_product_rows(self, session: Session) -> list[dict]:
        products = self.get_all_products(session)

        rows: list[dict] = []

        for product in products:
            category = self.category_dao.get(session, product.category_id)
            location = self.location_dao.get(
                session,
                product.storage_location_id,
            )

            rows.append(
                {
                    "product_id": product.product_id,
                    "name": product.name,
                    "category": category.name if category else "-",
                    "category_id": product.category_id,
                    "storage_location": location.name if location else "-",
                    "storage_location_id": product.storage_location_id,
                    "quantity": product.quantity,
                    "minimum_stock": product.minimum_stock,
                    "status": product.status,
                }
            )

        return rows
   
    def get_product_statistics(self, rows: list[dict]) -> dict:
        return {
            "total_products": len(rows),
            "low_stock": sum(
                1 for row in rows
                if int(row["quantity"]) <= int(row["minimum_stock"])
            ),
            "category_count": len(
                {row["category_id"] for row in rows}
            ),
            "total_units": sum(
                int(row["quantity"]) for row in rows
            ),
            "status_values": sorted(
                {
                    str(row.get("status", "")).strip()
                    for row in rows
                    if row.get("status")
                }
            ),
        }

    def filter_product_rows(
        self,
        rows: list[dict],
        search_text: str,
        selected_category: str,
        selected_status: str,
    ) -> list[dict]:
        text = search_text.strip().lower()

        filtered: list[dict] = []

        for row in rows:
            if (
                selected_category != "all"
                and str(row.get("category_id")) != str(selected_category)
            ):
                continue

            if (
                selected_status != "all"
                and str(row.get("status", "")).lower()
                != str(selected_status).lower()
            ):
                continue

            if text:
                haystack = " ".join(
                    [
                        str(row.get("name", "")),
                        str(row.get("category", "")),
                        str(row.get("storage_location", "")),
                        str(row.get("status", "")),
                        str(row.get("product_id", "")),
                    ]
                ).lower()

                if text not in haystack:
                    continue

            filtered.append(row)

        return filtered