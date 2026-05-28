# Inventory Management Projekt - Dokumentation Vorlage

# 📦 Inventory Management Project

![Dashboard Screenshot](app/docs/architecture-diagrams/ui_main_menu.png)

---

Dieses Projekt wurde im Rahmen des Moduls Objektorientierte Programmierung im Studiengang Wirtsachtsinformatik an der FHNW entwickelt. Ziel des Projekts ist die Konzeption und Umsetzung eines strukturierten Backend-Systems unter Einsatz moderner Python-Technologien, klarer Architekturprinzipien sowie einer ORM-basierten Datenbankanbindung.

---

## 📖 Table of Contents
[🧐 About the Project](#-about-the-project)

- [📝 Application Requirements](#-application-Requirements)
- [📖 Scenario]
- 📖 User Stories
- 🧩 Use Cases
- 🏛️ High Level Package Diagram
- 🏗️ Architecture
- 🗄️ Database and ORM
- ✅ Project Requirements
- 📂 Repository Structure
- 🚀 How to Run
- 💻 Usage
- 🧪 Testing
- 👥 Team & Contributions
- 📝 License

---


## 📝 Application Requirements

In small and medium-sized enterprises, inventory management is often performed manually or with inadequate tools. This leads to:
- Inconsistent data
- Lack of transparency in stock levels
- Poor traceability of movements

A structured system is necessary to store and manage data reliably.

---

### 📖 Scenario

The application allows users to:

- Manage products, categories, and storage locations  
- Record inventory movements  
- Track stock levels and detect low stock  
- Manage loans and returns of items  
- Store all data in a relational database  
- Export data for reporting purposes  

---

## 📖 User Stories

### 1. Manage Products
**As a user, I want to create and manage products.**

- **Inputs:** Product name, category, storage location 
- **Outputs:** Stored product

___

### 2. Manage Categories and Storage Locations
**As a user, I want to define categories and storage locations.**

- **Input:** Category/storage location data
- **Output:** Stored entries

---

### 3. Record Inventory Movements
**As a user, I want to document movements in the inventory.**

- **Input:** Product, quantity, user
- **Output:** Movement record

---

### 4. Manage Users
**As a user, I want to manage users.**

- **Input:** User data
- **Output:** Stored user

---

### 5. Monitor Low Stock
**As a user, I want to receive alerts when stock levels are low so that I can reorder items in time.**

- **Inputs:** Product ID, current quantity, minimum stock level.
- **Outputs:** Visual low stock warning in the UI.

---

### 6. Loan and Return Items
**As a staff member, I want to borrow and return products to track their current usage.**

- **Inputs:** Product, staff member (user), return deadline.
- **Outputs:** Updated movement record and loan status.

---

### 7. Export Data (Admin only)
**As an admin, I want to export product lists and movement data to CSV for external reporting.**

- **Inputs:** Selection of data (Products or Movements), date range. 
- **Outputs:** Generated CSV file.

---

### 8. View Inventory History
**As an admin, I want to see a log of all past movements to track who changed what and when.**

- **Inputs:** Product ID or User ID.
- **Outputs:** List of movements with timestamps and responsible users.

---

### 9. Manage Specific Categories (Sub-types)
**As an admin, I want to define if a category is for sale or for loan to apply different rules.**

- **Inputs:** Category name, type (SaleCategory or LoanCategory), specific attributes like return deadline or min stock level.
- **Outputs:** Specialized category entry.

---

## 🧩 Use Cases

![Use Case Diagram](app/docs/architecture-diagrams/use_case_diagram.png)

### Main Use Cases

- Manage inventory entities (CRUD)  
- Process goods transactions (in/out)  
- Manage loans and returns  
- Audit and export history (admin)  
- User authentication and roles  

### Actors

- Staff
- Admin

---

### Wireframes / Mockups

![Dashboard Screenshot](app/docs/architecture-diagrams/ui_product.png)

![Dashboard Screenshot](app/docs/architecture-diagrams/ui_product_admin.png)

![Dashboard Screenshot](app/docs/architecture-diagrams/ui_product_staff.png)
---

## 🏛️ High level package diagram
![Dashboard Screenshot](app/docs/architecture-diagrams/hige-level-package-diagram.png.png)
## 🏗️ Architecture
![UML Class Diagram](app/docs/architecture-diagrams/Class_diagram.drawio.png)

### Layers

- **Presentation Layer (NiceGUI):** UI components and user interaction  
- **Application Layer (Services):** business logic and validation  
- **Persistence Layer:** database access via ORM  

### Layer Responsibilities

- **Views:** handle UI and user interaction  
- **Services:** implement business rules and workflows  
- **Models:** represent domain entities and relationships  
- **Database:** manage persistence and connections  

### Design Decisions

- Separation of concerns
- Modular and extensible structure
- Use of an ORM (SQLModel)
- Backend-first approach
- Preparation for future UI integration

### Patterns Used

- Layered architecture
- ORM pattern
- Repository-like structure

---
## 🗄️ Database and ORM

![ER Diagram](app/docs/architecture-diagrams/er_diagram.png)

The application uses **SQLModel** to map domain objects to a SQLite database.

### Entities

- `Product`
- `Category`
- `StorageLocation`
- `User`
- `StockMovement`

## Relationships

### 1. One-to-Many (1→n)

- `Category` → `Product`: One category (e.g., "Electronics") contains many products.
- `StorageLocation` → `Product`: One shelf or room holds many different items.
- `User` → `StockMovement`: One person can perform many stock changes.
- `Product` → `StockMovement``: One item has a long history of many ins and outs.

### 2. Inheritance ("Is-A")

- `User` ← `Admin` / `Staff`: An Admin is a User with extra permissions.
- `Category` ← `SaleCategory` / `LoanCategory`: A LoanCategory is a Category with a return deadline.

---

## ✅ Project Requirements

### 1. Browser-based App (NiceGUI)

The application provides a modern browser-based inventory management system built with NiceGUI. Users can:

* Navigate an interactive dashboard with real-time inventory statistics, low-stock alerts, charts, and analytics
* Manage products, categories, users, and storage locations through a responsive web interface
* Search, filter, edit, and organize inventory data dynamically
* Track stock movements and inventory activity directly from the interface
* Access different functionality depending on Admin or Staff roles
* Use integrated frontend workflows such as login/logout handling, navigation, and product management

**Architecture note:**
The browser acts as a thin client, while business logic, authentication, validation, and inventory workflows are handled server-side in the NiceGUI application.

---

### 2. Data Validation

The application validates user input to ensure data consistency and prevent invalid inventory operations.

Implemented validation features include:

* Preventing negative or invalid stock quantities
* Minimum stock validation and low-stock warnings
* Duplicate prevention for users, categories, and storage locations
* Validation of positive integer quantities
* Login and password validation with encrypted credentials
* Role-based permission checks for restricted actions

### Role-Based Access Control

The application differentiates between **Admin** and **Staff** users:

* **Staff users** can manage products, use filters, and edit inventory-related data
* **Admin users** have additional permissions such as managing categories, storage locations, and users
* User management pages and administrative actions are hidden from Staff accounts
* Navigation and UI elements dynamically change depending on the logged-in user role

---

### 3. Database Management

All relevant data is managed using SQLModel and SQLAlchemy ORM, ensuring a clean separation between database logic and application code.

Managed entities include:

* Users with role-based authentication
* Products, categories, and storage locations
* Inventory movement history linked to users and timestamps
* Product-category and product-location relationships
* Seeded demo data for development and testing

### Technology

* Python 3.x
* NiceGUI
* SQLModel
* SQLAlchemy
* SQLite
* pytest

---

### 📚 Libraries Used

* **nicegui** – UI framework
* **sqlmodel** – ORM
* **sqlalchemy** – database toolkit
* **bcrypt** – password hashing
* **pytest** – testing

---

## 📂 Repository Structure

```text
.
├── README.md                         # Project overview, setup instructions and documentation
├── requirements.txt                  # Python dependencies for the project
├── pytest.ini                        # Pytest configuration

└── app
    ├── main.py                       # Main entry point of the NiceGUI application
    ├── init_db.py                    # Initializes the database structure
    ├── console_app.py                # Optional console version for testing business logic

    ├── data_access
    │   ├── db.py                     # Database engine and session configuration
    │   ├── dao.py                    # DAO layer for database access
    │   └── seed.py                   # Inserts initial test/demo data into the database

    ├── models
    │   ├── category.py               # SQLModel entity for product categories
    │   ├── product.py                # SQLModel entity for inventory products
    │   ├── storagelocation.py        # SQLModel entity for storage locations
    │   ├── movement.py               # SQLModel entity for stock movements
    │   └── user.py                   # SQLModel entity for application users

    ├── services
    │   ├── category_services.py      # Business logic for categories
    │   ├── dashboard_services.py     # Business logic for dashboard statistics
    │   ├── location_services.py      # Business logic for storage locations
    │   ├── movement_services.py      # Business logic for stock movements
    │   ├── product_services.py       # Business logic for products
    │   └── user_service.py           # Business logic for users and authentication

    ├── views
    │   ├── layout.py                 # Shared page layout and navigation shell
    │   ├── auth_state.py             # Stores the current logged-in user state
    │   ├── login.py                  # Login page
    │   ├── dashboard.py              # Dashboard page
    │   ├── products_page.py          # Product management page
    │   ├── categories.py             # Category management page
    │   ├── locations.py              # Storage location management page
    │   ├── movements.py              # Stock movement and product history page
    │   └── users.py                  # User management page

    ├── tests                         # Shared pytest fixtures and unit tests

    └── docs                          # Architecture diagrams and UI screenshots

```
---

### How to Run

### 1. Project Setup
- Python 3.13 (or the course version) is required
- Create and activate a virtual environment:
   - **macOS/Linux:**
      ```bash
      python3 -m venv .venv
      source .venv/bin/activate
      ```
   - **Windows:**
      ```bash
      python -m venv .venv
      .venv\Scripts\Activate
      ```
- Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### 2. Configuration
- Ensure the SQLite database is available.
- If needed, initialize and seed the database:
   ```bash
  python3 -m app.seedData --init-db
  python3 -m app.seedData --seed
  python3 -m app.seedData --init-db --seed
   ```

### 3. Launch
- Start the NiceGUI app:
   ```bash
   python3 -m app.main
   ```
- Open the URL printed in the console.
  ### 4. Demo Login

## Admin
Username: admin
Password: admin123
## Staff
Username: staff
Password: staff123

### 4. Usage (document as steps)

> 🚧 Describe the main application workflows


1. Open the dashboard in the browser
2. Create categories and storage locations
3. Add new products and assign them
4. Record stock movements (check-in / check-out)
5. Perform loan and return operations
6. Monitor low stock warnings
7. Export data to CSV (admin only)

> 🚧 Add UI screenshots of the main screens (dashboard, products, movements)


---

## 🧪 Testing

The project includes automated unit and service-level tests implemented with pytest.

**Test Scope:**
Overall 27 automated tests were implemented and executed successfully.

The tests cover:
- CategoryServices
- LocationServices
- ProductServices
- UserService
- MovementService

**Tested Functionality:**
The following functionalities were tested:
- Category creation, update, and deletion
- Storage location management
- Product creation and validation
- Product availability checks
- User authentication and role validation
- Stock movement creation
- Validation of invalid product, user, and location references
- Prevention of invalid stock movements
- Database persistence and service logic validation

**Test Enviroment:**

The test use:
- pytest
- SQLite in-memory database
- SQLModel ORM
- pytest fixtures for isolated test data

**Test Execution:**

Command used to execute all tests:
```bash
python -m pytest app/tests -v
```

**Test Result:**
- 27 tests passed
- 0 failed
- 0 errors

## Testing Screenshots

### Categories Page
![Pytest Screenshot](app/docs/Screenshot%20Tests-main.jpg)

**Test Case Documentation:**

The project documentation includes:
- detailed test cases
- automated testing reports
- pytest execution screenshots
The documentation files are available in:
app/docs

**Template for writing test cases:**
1. Test case ID – unique identifier (e.g., TC_001)
2. Test case title/description – What is the test about?
3. Preconditions – Requirements before executing the test
4. Test steps – Actions to perform
5. Test data/input
6. Expected result
7. Actual result
8. Status – pass or fail
9. Comments – Additional notes or detected issues

## 📊 Automated Test Overview

![Automated Test Overview](app/docs/Automated%20Test%20Case%20Overview1.jpg)


## 📋 Example Test Cases

![Test Case 1](app/docs/Test%20Cases%201.jpg)

![Test Case 2](app/docs/Test%20Cases_2.jpg)

## 📄 Full Test Reports

- [Open PDF Report](app/docs/Automated%20Testing%20Report%20.pdf)
- [Automatisierter Testbericht](app/docs/Automatisierter%20Testberich.pdf)

---

## 👥 Team & Contributions

We are a team of students from **FHNW** (University of Applied Sciences and Arts Northwestern Switzerland).

| Avatar | Name | Contribution  | GitHub |
| :---: | :--- | :--- | :--- |
| 👨‍💻 | Mahmut Altun       | NiceGUI Frontend development, frontend implementation and product features|[@mahmutaltun25](https://github.com/mahmutaltun25)| 
| 👩‍💻| Josselyn Cabrera   | Database architecture, ORM models, login, location and user features |[@Jossych18](https://github.com/Jossych18)| 
| 👩‍💻| Nataliia Zvarych   | Backend logic, services, dashboard and movement features             |[@NataliiaZvarych](https://github.com/NataliiaZvarych)| 
| 👨‍💻| Aydin Ada          | Testing, documentation and category features                         |[@AydinAdaFHNW](https://github.com/AydinAdaFHNW) | 



---

## 📝 License

Distributed under the **MIT License**. See `LICENSE` for more information.
