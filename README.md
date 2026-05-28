# 📦 Inventory Management Projekt - Dokumentation Vorlage

![Dashboard Screenshot](app/docs/architecture-diagrams/dashboard.png)

---
## 📖 Table of Contents

* [📌 Project Overview](#-project-overview)
* [🎯 Project Goals](#-project-goals)
* [⚙️ Core Functionalities](#️-core-functionalities)
* [📖 User Stories](#-user-stories)
* [🧩 Use Cases](#-use-cases)
* [🏛️ High Level Package Diagram](#️-high-level-package-diagram)
* [🏗️ Architecture](#️-architecture)
* [🗄️ Database and ORM](#️-database-and-orm)
* [✅ Project Requirements](#-project-requirements)
* [🛠️ Technologies Used](#️-technologies-used)
* [📂 Repository Structure](#-repository-structure)
* [🚀 How to Run](#-how-to-run)
* [🧪 Testing](#-testing)
* [👥 Team & Contributions](#-team--contributions)
* [📝 License](#-license)

---
# 📌 Project Overview

## Motivation and Justification of the Topic

Inventory management is a common challenge in many small and medium-sized businesses.  
In many cases, stock is still managed manually using spreadsheets or paper-based systems, which often leads to:

- inconsistent or duplicated data,
- missing transparency of stock levels,
- difficulties tracking inventory movements,
- inefficient organization of storage locations,
- and limited control over user responsibilities.

For this reason, we decided to develop an **Inventory Management System** that centralizes inventory-related processes in a single application.

The topic was chosen because it combines several important software engineering concepts covered in the Object-Oriented Programming module, including:

- object-oriented design,
- layered architecture,
- database management,
- ORM integration,
- user management,
- validation logic,
- and interactive user interfaces.

Additionally, the project reflects a realistic business scenario and allowed us to implement both backend logic and frontend interaction in a practical way.

---

# 🎯 Project Goals

The main goal of the project is to design and implement a structured and maintainable inventory management application using modern Python technologies.

The system should provide:

- reliable inventory tracking,
- centralized data management,
- role-based user management,
- inventory movement tracking,
- filtering and search functionality,
- low-stock monitoring,
- and a modern browser-based interface.

Another important objective was to apply clean software architecture principles by separating responsibilities into:

- Models
- DAO Layer
- Service Layer
- View Layer

This layered architecture improves maintainability, scalability, readability, and separation of concerns.

---

# ⚙️ Core Functionalities

The application currently supports the following features:

## 📦 Inventory Management

- Create, edit, and delete products
- Organize products into categories
- Assign products to storage locations
- Track stock quantities

---

## 🔄 Inventory Movements

- Record stock IN and OUT movements
- Track movement history
- Store timestamps and responsible users

---

## 👥 User Management

- Create and manage users
- Assign roles (Admin / Staff)
- Reset passwords
- Display online/offline user status

---

## 🔍 Filtering and Search

- Filter users by role and status
- Filter storage locations by utilization and product availability
- Search dynamically across entities

---

## 📊 Statistics and Monitoring

- Display total inventory movements
- Show most active users
- Monitor users without movements
- Detect low-stock products

---

## 🗄️ Data Management

- Store data in a relational SQLite database
- Use SQLModel and SQLAlchemy ORM
- Seed demo data for testing and development

---

# 📖 User Stories

## 1. Manage Products

**As a user, I want to create and manage products.**

- **Inputs:** Product name, category, storage location, quantity
- **Outputs:** Stored and updated product entries

---

## 2. Manage Categories and Storage Locations

**As a user, I want to define categories and storage locations.**

- **Inputs:** Category data, storage location data
- **Outputs:** Stored categories and locations

---

## 3. Record Inventory Movements

**As a user, I want to document inventory movements in the system.**

- **Inputs:** Product, quantity, movement type, responsible user
- **Outputs:** Movement record with timestamp

---

## 4. Manage Users and Roles

**As an admin, I want to manage users and assign roles.**

- **Inputs:** User information, role selection, password reset
- **Outputs:** Updated user accounts and permissions

---

## 5. Monitor Low Stock

**As a user, I want to receive alerts when stock levels are low so that I can reorder items in time.**

- **Inputs:** Product quantity, minimum stock level
- **Outputs:** Visual low-stock warning in the UI

---

## 6. View Inventory History

**As an admin, I want to see inventory movement history to track changes and responsibilities.**

- **Inputs:** Product ID, user ID, movement filters
- **Outputs:** Movement records with timestamps and responsible users

---

## 7. Search and Filter Data

**As a user, I want to quickly search and filter products, locations, and users.**

- **Inputs:** Search text, role filters, status filters
- **Outputs:** Dynamically filtered tables and results

---

## 8. Monitor User Activity

**As an admin, I want to monitor user activity and online status information.**

- **Inputs:** User movement records and login activity
- **Outputs:** Activity dashboard with statistics and status overview

---

## 🧩 Use Cases

<img width="1536" height="1024" alt="Use case" src="https://github.com/user-attachments/assets/35b73d16-881f-480e-a797-b57ad84f8c3c" />


## Main Use Cases

- Manage inventory entities (CRUD operations)
- Process inventory movements (stock in / stock out)
- Monitor stock levels and low-stock alerts
- Search and filter products, users, and locations
- Manage users and roles (admin)
- Monitor user activity and online status
- View inventory movement history

---

## Actors

### **Staff**

- Manage products and inventory
- Record stock movements
- Search and filter inventory data
- - Access inventory history and dashboard information

---

### **Admin**

- Manage users and permissions
- Monitor user activity and statistics
- Access inventory history and dashboard information

---

### Wireframes / Mockups

## Login
![Products](app/docs/architecture-diagrams/login.png)

## Products
![Products](app/docs/architecture-diagrams/products.png)

## Categories
![Categories](app/docs/architecture-diagrams/categories.png)

## Locations
![Locations](app/docs/architecture-diagrams/locations.png)

## Movements
![Movements](app/docs/architecture-diagrams/movements.png)

## Users
![Users](app/docs/architecture-diagrams/users.png)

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
- Preparation for future feature extensions

### Patterns Used

- Layered architecture
- ORM pattern
- Repository-like structure

---
## 🗄️ Database and ORM

![ER Diagram](app/docs/architecture-diagrams/er_diagram.png)

The application uses **SQLModel** and **SQLAlchemy ORM** to map domain objects to a SQLite database while maintaining a clean separation between business logic and persistence logic.

---

## Entities

- `Product`
- `Category`
- `StorageLocation`
- `User`
- `StockMovement`

---

## Relationships

### 1. One-to-Many (1→n)

- `Category` → `Product`  
  One category can contain many products.

- `StorageLocation` → `Product`  
  One storage location can contain multiple products.

- `User` → `StockMovement`  
  One user can perform many inventory movements.

- `Product` → `StockMovement`  
  One product can have multiple movement records over time.

---

## Role-Based User Management

The application uses role-based access control with two user roles:

- `Admin`
- `Staff`

Admin users have additional permissions such as:

- Managing users and roles
- Monitoring user activity
- Manage Categories, Locations, Movements
- Set login Password

---

# ✅ Project Requirements

## 1. Browser-based Application (NiceGUI)

The application provides a modern browser-based inventory management system built with **NiceGUI**.

Users can:

- Navigate through an interactive dashboard with inventory statistics and activity monitoring
- Manage products, categories, users, and storage locations
- Search, filter, edit, and organize inventory data dynamically
- Record inventory movements directly from the web interface
- Monitor low-stock products and movement history
- Access role-based functionality depending on Admin or Staff permissions
- Use integrated login/logout workflows and user management features

**Architecture note:**  
The browser acts as a thin client, while business logic, authentication, validation, and inventory workflows are handled server-side in the NiceGUI application.

---

## 2. Data Validation

The application validates user input to ensure data consistency and prevent invalid inventory operations.

Implemented validation features include:

- Preventing negative or invalid stock quantities
- Low-stock monitoring and validation
- Duplicate prevention for users, categories, and storage locations
- Validation of positive integer quantities
- Login and password validation with encrypted credentials
- Role-based permission checks for restricted actions
- Filter and search validation for dynamic tables

---

## 3. Role-Based Access Control

The application differentiates between **Admin** and **Staff** users.

### Staff users can:

- Manage products
- Record stock movements
- Use search and filter functions
- Access inventory history and dashboard statistics

### Admin users additionally can:

- Manage categories, locations, movements and users
- Change user roles
- Reset passwords
- View user activity and online status

Navigation and UI components dynamically adapt depending on the logged-in user role.

---

## 4. Database Management

All relevant data is managed using **SQLModel** and **SQLAlchemy ORM**, ensuring a clean separation between database logic and application code.

Managed entities include:

- Users with role-based authentication
- Products, categories, and storage locations
- Inventory movement history linked to users and timestamps
- Product-category and product-location relationships
- Seeded demo data for development and testing

---

# 🛠️ Technologies Used

The project was implemented using:

- Python 3.x
- NiceGUI
- SQLModel
- SQLAlchemy
- SQLite
- bcrypt
- pytest

The application follows a layered architecture and uses ORM-based database communication to ensure clean separation between business logic and persistence logic.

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
  # initialize DB (creates tables)
  python -m app.init_db

  # seed demo data
  python -m app.data_access.seed

  # re-seed from scratch (remove DB file first)
  rm inventory.db
  python -m app.data_access.seed
   ```

### 3. Launch
- Start the NiceGUI app:
   ```bash
  python -m app.main
   ```
- Open the URL printed in the console.

### 4. Demo Login

## Demo credentials (seeded)

- Admin: `Admin` / `admin123`
- Staff: `Staff` / `staff123`

### 4. Usage (document as steps)

The application workflow typically follows these steps:

1. Open the dashboard in the browser.
2. Log in as Admin or Staff user.
3. Create categories and storage locations.
4. Add and manage products.
5. Record stock movements (stock in / stock out).
6. Monitor inventory statistics and low-stock warnings.
7. Search and filter products, users, and locations.
8. Manage users and permissions (admin only).

UI screenshots and interface examples are available in the **Wireframes / Mockups** section above.


---

## 🧪 Testing

The project includes automated unit and service-level tests implemented with pytest.

**Test Scope:**
Overall 25 automated tests were implemented and executed successfully.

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
- 25 tests passed
- 0 failed
- 0 errors

## Testing Screenshots

### Categories Page
![Pytest Screenshot](app/docs/Screenshot%20test.jpg)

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

![Automated Test Overview](app/docs/Automated%20Test%20Case%20Overview%20new.jpg)


## 📋 Example Test Cases

![Test Cases 1](app/docs/Test_Cases_1.jpg)

![Test Cases 2](app/docs/Test_Cases_2.jpg)

## 📄 Full Test Reports

- [Automated Testing Report](app/docs/Automated%20Testing%20Report%20new.pdf)
- [Automatisierter Testbericht](app/docs/Automatisierter%20Testberich%20new.pdf)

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
