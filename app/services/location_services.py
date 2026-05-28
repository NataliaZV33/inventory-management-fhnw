from typing import List

from sqlmodel import Session

from app.data_access.dao import (
    ProductDAO,
    StorageLocationDAO,
)
from app.models import StorageLocation


class LocationServices:
    def __init__(
        self,
        location_dao: StorageLocationDAO,
        product_dao: ProductDAO | None = None,
    ):
        self.location_dao = location_dao
        self.product_dao = product_dao

    def create_location(
        self,
        session: Session,
        location_data: dict,
    ) -> StorageLocation:

        name = str(
            location_data.get("name") or ""
        ).strip()

        shelf_number = str(
            location_data.get("shelf_number") or ""
        ).strip()

        if not name:
            raise ValueError(
                "Location name is required"
            )

        existing_locations = self.location_dao.get_all(
            session
        )

        if any(
            location.name.lower() == name.lower()
            for location in existing_locations
        ):
            raise ValueError(
                "Location name already exists"
            )

        location = StorageLocation(
            name=name,
            shelf_number=shelf_number or None,
        )

        return self.location_dao.create(
            session,
            location,
        )

    def get_location(
        self,
        session: Session,
        location_id: int,
    ) -> StorageLocation:

        location = self.location_dao.get(
            session,
            location_id,
        )

        if not location:
            raise ValueError(
                "Location not found"
            )

        return location

    def get_all_storage_locations(
        self,
        session: Session,
    ) -> List[StorageLocation]:

        return self.location_dao.get_all(
            session
        )

    def update_location(
        self,
        session: Session,
        location_id: int,
        data: dict,
    ) -> StorageLocation:

        name = str(
            data.get("name") or ""
        ).strip()

        shelf_number = str(
            data.get("shelf_number") or ""
        ).strip()

        if not name:
            raise ValueError(
                "Location name is required"
            )

        location = self.location_dao.update(
            session,
            location_id,
            {
                "name": name,
                "shelf_number": shelf_number or None,
            },
        )

        if not location:
            raise ValueError(
                "Location not found or update failed"
            )

        return location

    def delete_location(
        self,
        session: Session,
        location_id: int,
    ) -> bool:

        if self.product_dao is None:
            raise ValueError(
                "Product DAO is required to delete a location"
            )

        products = self.product_dao.get_all(
            session
        )

        assigned_products = [
            product for product in products
            if product.storage_location_id == location_id
        ]

        if assigned_products:
            raise ValueError(
                "Cannot delete location because "
                "products are still assigned to it."
            )

        result = self.location_dao.delete(
            session,
            location_id,
        )

        if not result:
            raise ValueError(
                "Location not found"
            )

        return result

    def get_location_overview(
        self,
        session: Session,
    ) -> dict:

        if self.product_dao is None:
            raise ValueError(
                "Product DAO is required "
                "to load location overview"
            )

        locations = self.location_dao.get_all(
            session
        )

        products = self.product_dao.get_all(
            session
        )

        product_count: dict[int, int] = {}
        stock_by_location: dict[int, int] = {}

        for product in products:
            location_id = product.storage_location_id

            product_count[location_id] = (
                product_count.get(location_id, 0) + 1
            )

            stock_by_location[location_id] = (
                stock_by_location.get(location_id, 0)
                + product.quantity
            )

        rows = []

        for location in locations:

            units = stock_by_location.get(
                location.storage_location_id,
                0,
            )

            products_in_location = product_count.get(
                location.storage_location_id,
                0,
            )

            rows.append({
                "id": location.storage_location_id,
                "name": location.name,
                "shelf": location.shelf_number or "-",
                "products": products_in_location,
                "units": units,
                "status": (
                    "Stored"
                    if products_in_location > 0
                    else "Empty"
                ),
                "utilization": min(
                    units * 5,
                    100,
                ),
            })

        active_count = len([
            row for row in rows
            if row["status"] == "Stored"
        ])

        empty_count = len([
            row for row in rows
            if row["status"] == "Empty"
        ])

        total_units = sum(
            row["units"]
            for row in rows
        )

        return {
            "total_locations": len(rows),
            "active_locations": active_count,
            "empty_locations": empty_count,
            "stored_products": len(products),
            "total_units": total_units,
            "chart_labels": [
                row["name"]
                for row in rows
            ],
            "chart_values": [
                row["units"]
                for row in rows
            ],
            "rows": rows,
        }

    def filter_location_rows(
        self,
        rows: list[dict],
        utilization_filter: str = "All Utilization",
        products_filter: str = "All Locations",
    ) -> list[dict]:

        filtered = rows.copy()

        if utilization_filter == "Low":
            filtered = [
                row for row in filtered
                if row["utilization"] < 30
            ]

        elif utilization_filter == "Medium":
            filtered = [
                row for row in filtered
                if 30 <= row["utilization"] <= 70
            ]

        elif utilization_filter == "High":
            filtered = [
                row for row in filtered
                if row["utilization"] > 70
            ]

        if products_filter == "Empty":
            filtered = [
                row for row in filtered
                if row["products"] == 0
            ]

        elif products_filter == "With Products":
            filtered = [
                row for row in filtered
                if row["products"] > 0
            ]

        return filtered