from collections import Counter
from typing import List
from sqlmodel import Session
from app.models import Category, Product
from app.data_access.dao import CategoryDAO, ProductDAO


class CategoryServices:

        def __init__(self, category_dao: CategoryDAO, product_dao: ProductDAO):
                self.category_dao = category_dao
                self.product_dao = product_dao

        def create_category(self, session: Session, category_data: dict) -> Category:
                """
                Create a new category after validating required fields.
                """
                if not category_data.get("name"):
                        raise ValueError("Category name is required")
                
                existing_categories = self.category_dao.get_all(session)

                for category in existing_categories:
                        if category.name.lower().strip() == category_data["name"].lower().strip():
                                raise ValueError("Category with this name already exists")

                category = Category(**category_data)

                return self.category_dao.create(session, category)

        def get_all_categories(self, session: Session) -> List[Category]:
                """
                Get all categories from the database.
                """
                return self.category_dao.get_all(session)

        def update_category(
                self,
                session: Session,
                category_id: int,
                data: dict
        ) -> Category:
                """
                Update a category by its ID.
                """
                existing = self.category_dao.get(session, category_id)

                if not existing:
                        raise ValueError("Category not found")

                if "name" in data and not str(data["name"]).strip():
                        raise ValueError("Category name is required")
                
                if "name" in data:
                        new_name = str(data["name"]).lower().strip()

                        existing_categories = self.category_dao.get_all(session)

                        for category in existing_categories:
                                if (
                                        category.category_id != category_id
                                        and category.name.lower().strip() == new_name
                                ):
                                        raise ValueError("Category with this name already exists")

                category = self.category_dao.update(
                        session,
                        category_id,
                        data,
                )

                if not category:
                        raise ValueError("Update failed")

                return category

        def delete_category(
                self,
                session: Session,
                category_id: int
        ) -> bool:
                """
                Delete a category only if no products are assigned to it.
                """
                category = self.category_dao.get(session, category_id)

                if not category:
                        raise ValueError("Category not found")

                products = self.product_dao.get_by_category_id(
                        session,
                        category_id,
                )

                if products:
                        raise ValueError(
                                "Category cannot be deleted because products are assigned to it"
                        )

                result = self.category_dao.delete(
                        session,
                        category_id,
                )

                if not result:
                        raise ValueError("Delete failed")

                return result

        def get_category_rows(self, session: Session) -> list[dict]:
                categories = self.category_dao.get_all(session)
                products = self.product_dao.get_all(session)

                product_count = Counter(
                        product.category_id for product in products
                )

                rows = []
                for category in categories:
                        rows.append({
                        "category_id": category.category_id,
                        "name": category.name,
                        "type": category.type,
                        "products": product_count.get(category.category_id, 0),
                        })

                return rows
        
        def get_category_statistics(self, rows: list[dict]) -> dict:
                return {
                        "total_categories": len(rows),
                        "sale_categories": len([row for row in rows if row["type"] == "sale"]),
                        "loan_categories": len([row for row in rows if row["type"] == "loan"]),
                        "used_categories": len([row for row in rows if row["products"] > 0]),
                        "empty_categories": len([row for row in rows if row["products"] == 0]),
                        "total_products": sum(row["products"] for row in rows),
                }
        
        def filter_category_rows(
                self,
                rows: list[dict],
                search_text: str,
                selected_type: str,
                selected_usage: str,
        ) -> list[dict]:
                text = search_text.strip().lower()

                filtered: list[dict] = []

                for row in rows:
                        if (
                                selected_type != "all"
                                and str(row.get("type", "")).lower() != selected_type
                        ):
                                continue

                        if selected_usage == "used" and int(row.get("products", 0)) == 0:
                                continue

                        if selected_usage == "empty" and int(row.get("products", 0)) > 0:
                                continue

                        if text:
                                haystack = " ".join(
                                        [
                                                str(row.get("category_id", "")),
                                                str(row.get("name", "")),
                                                str(row.get("type", "")),
                                                str(row.get("products", "")),
                                        ]
                                ).lower()

                                if text not in haystack:
                                        continue

                        filtered.append(row)

                return filtered