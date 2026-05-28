import bcrypt
from app.data_access.db import get_session, create_db_and_tables
from app.models import Category, StorageLocation, User, Product
from sqlmodel import select


def hash_password(password: str) -> str:
    hashed_password = bcrypt.hashpw(
        password.encode(),
        bcrypt.gensalt(),
    )
    return hashed_password.decode()


def seed_database():
    create_db_and_tables()

    with get_session() as session:
        existing_category = session.exec(select(Category)).first()
        existing_user = session.exec(select(User)).first()
        existing_location = session.exec(select(StorageLocation)).first()

        if existing_category or existing_user or existing_location:
            print("Seed data already exists. Skipping seed.")
            return

        # categories (5)
        electronics = Category(name="Electronics", type="sale")
        office = Category(name="Office", type="sale")
        tools = Category(name="Tools", type="loan")
        cleaning = Category(name="Cleaning", type="consumable")
        stationery = Category(name="Stationery", type="consumable")

        # storage locations (10)
        shelf_a1 = StorageLocation(name="Shelf A1")
        shelf_a2 = StorageLocation(name="Shelf A2")
        shelf_a3 = StorageLocation(name="Shelf A3")
        shelf_a4 = StorageLocation(name="Shelf A4")
        shelf_b1 = StorageLocation(name="Shelf B1")
        shelf_b2 = StorageLocation(name="Shelf B2")
        shelf_b3 = StorageLocation(name="Shelf B3")
        workshop = StorageLocation(name="Workshop")
        warehouse_1 = StorageLocation(name="Warehouse 1")
        warehouse_2 = StorageLocation(name="Warehouse 2")

        users = [
            User(
                name="Admin",
                role="admin",
                password_hash=hash_password("admin123"),
            ),
            User(
                name="Staff",
                role="staff",
                password_hash=hash_password("staff123"),
            ),
        ]

        # add all created categories and locations plus users
        session.add_all(
            [
                electronics,
                office,
                tools,
                cleaning,
                stationery,
                shelf_a1,
                shelf_a2,
                shelf_a3,
                shelf_a4,
                shelf_b1,
                shelf_b2,
                shelf_b3,
                workshop,
                warehouse_1,
                warehouse_2,
            ] + users
        )

        session.commit()

        # refresh all created objects to get their generated ids
        for obj in (electronics, office, tools, cleaning, stationery,
                shelf_a1, shelf_a2, shelf_a3, shelf_a4, shelf_b1,
                shelf_b2, shelf_b3, workshop, warehouse_1, warehouse_2):
            session.refresh(obj)

        # more products (some intentionally below minimum_stock to trigger low-stock warnings)
        products = [
            Product(name="A4 Paper", description="500 sheets", quantity=8, minimum_stock=10,
                category_id=office.category_id, storage_location_id=shelf_a1.storage_location_id),
            Product(name="USB-C Cable", description="2m cable", quantity=15, minimum_stock=5,
                category_id=electronics.category_id, storage_location_id=shelf_a2.storage_location_id),
            Product(name="Drill", description="18V battery drill", quantity=1, minimum_stock=2,
                category_id=tools.category_id, storage_location_id=workshop.storage_location_id),
            Product(name="Screwdriver Set", description="6 pcs", quantity=12, minimum_stock=5,
                category_id=tools.category_id, storage_location_id=shelf_a3.storage_location_id),
            Product(name="Office Chair", description="Ergonomic", quantity=2, minimum_stock=1,
                category_id=office.category_id, storage_location_id=warehouse_1.storage_location_id),
            Product(name="Laundry Detergent", description="5L", quantity=4, minimum_stock=10,
                category_id=cleaning.category_id, storage_location_id=shelf_b1.storage_location_id),
            Product(name="All-purpose Cleaner", description="1L", quantity=0, minimum_stock=5,
                category_id=cleaning.category_id, storage_location_id=shelf_b2.storage_location_id),
            Product(name="Printer Ink", description="Black", quantity=6, minimum_stock=10,
                category_id=stationery.category_id, storage_location_id=shelf_a4.storage_location_id),
            Product(name="Notepad", description="A5, 50 pages", quantity=25, minimum_stock=10,
                category_id=stationery.category_id, storage_location_id=shelf_b3.storage_location_id),
            Product(name="HDMI Cable", description="2m", quantity=3, minimum_stock=5,
                category_id=electronics.category_id, storage_location_id=warehouse_2.storage_location_id),
            Product(name="Stapler", description="Standard", quantity=7, minimum_stock=5,
                category_id=stationery.category_id, storage_location_id=shelf_a1.storage_location_id),
            Product(name="Box of Screws", description="100 pcs", quantity=0, minimum_stock=20,
                category_id=tools.category_id, storage_location_id=warehouse_1.storage_location_id),
        ]

        session.add_all(products)
        session.commit()

        print("Seed data inserted successfully.")


if __name__ == "__main__":
    seed_database()