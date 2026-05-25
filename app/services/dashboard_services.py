from app.services import *
from app.data_access.dao import *


class DashboardService:
    def __init__(
        self,
        product_service: ProductServices,
        category_service: CategoryServices,
        location_service: LocationServices,
        user_service: UserService,
        movement_service: MovementService,
    ):
        self.product_service = product_service
        self.category_service = category_service
        self.location_service = location_service
        self.user_service = user_service
        self.movement_service = movement_service

    def get_dashboard_data(self, session) -> dict:
        products = self.product_service.get_all_products(session)
        categories = self.category_service.get_all_categories(session)
        locations = self.location_service.get_all_storage_locations(session)
        users = self.user_service.get_all_users(session)
        movements = self.movement_service.get_all_movements(session)

        product_names = {
            product.product_id: product.name for product in products
        }

        user_names = {
            user.user_id: user.name for user in users
        }

        low_stock_products = [
            product for product in products
            if product.quantity <= product.minimum_stock
        ][:5]

        recent_movements = sorted(
            movements,
            key=lambda item: item.timestamp,
            reverse=True,
        )[:5]

        category_names = {
            category.category_id: category.name
            for category in categories
        }

        category_count = {}

        for product in products:
            category_name = category_names.get(
                product.category_id,
                "Unknown",
            )
            category_count[category_name] = (
                category_count.get(category_name, 0) + 1
            )

        category_chart_data = [
            {
                "name": category_name,
                "value": count,
            }
            for category_name, count in category_count.items()
        ]

        stock_by_location = {}

        for product in products:
            location_id = product.storage_location_id

            stock_by_location[location_id] = (
                stock_by_location.get(location_id, 0)
                + product.quantity
            )

        location_names = []
        location_units = []

        for location in locations:
            location_names.append(location.name)

            location_units.append(
                stock_by_location.get(
                    location.storage_location_id,
                    0,
                )
            )

        return {
            "total_products": len(products),
            "total_quantity": sum(product.quantity for product in products),
            "low_stock": len(low_stock_products),
            "total_movements": len(movements),
            "categories": len(categories),
            "locations": len(locations),
            "users": len(users),
            "low_stock_products": low_stock_products,
            "category_chart_data": category_chart_data,
            "location_names": location_names,
            "location_units": location_units,
            "recent_movements": [
                {
                    "movement_id": movement.movement_id,
                    "product": product_names.get(movement.product_id, "-"),
                    "user": user_names.get(movement.user_id, "-"),
                    "quantity": movement.quantity,
                    "movement_type": movement.movement_type,
                    "timestamp": movement.timestamp.strftime("%d.%m.%Y %H:%M")
                    if movement.timestamp
                    else "-",
                }
                for movement in recent_movements
            ],
        }