# Relational Databases & REST API Development Project

## Overview
Create a fully functional **e-commerce API** using **Flask**, **Flask-SQLAlchemy**, **Flask-Marshmallow**, and **MySQL**. The API will manage **Users**, **Orders**, and **Products** with proper relationships, including One-to-Many and Many-to-Many associations.  
- Set up a MySQL database
- Define models with SQLAlchemy
- Implement serialization with Marshmallow
- Develop RESTful CRUD endpoints

---

## Relationships

- **One-to-Many:** One User → Many Orders  
  A user can place multiple orders.  

- **Many-to-Many:** Many Orders ↔ Many Products  
  An order can contain multiple products, and a product can belong to multiple orders.  
  (This requires an **association table**.)

> Review Lesson 3: Intro to ORM’s to help set up your database models with the appropriate relationships.

---

# Relational Databases & REST API Development Project

## Overview
Create a fully functional **e-commerce API** using **Flask**, **Flask-SQLAlchemy**, **Flask-Marshmallow**, and **MySQL**.  

The API will manage **Users**, **Orders**, and **Products** with proper relationships:

- **One-to-Many:** One User → Many Orders
- **Many-to-Many:** Many Orders ↔ Many Products (requires an association table)

Learn to:
- Set up a MySQL database
- Define models with SQLAlchemy
- Implement serialization with Marshmallow
- Develop RESTful CRUD endpoints

---

## Relationships

- **User → Orders:** One-to-Many  
  - A user can place multiple orders.

- **Orders ↔ Products:** Many-to-Many  
  - An order can contain multiple products.  
  - A product can belong to multiple orders.  
  - Implement using an **association table**.

---

## Database Models

### User
- Columns:
  - `id` (Integer, primary key, auto-increment)
  - `name` (String, required)
  - `address` (String, required)
  - `email` (String, unique, required)
- Relationships:
  - **One-to-Many**: `orders` (User → Orders)

### Order
- Columns:
  - `id` (Integer, primary key, auto-increment)
  - `order_date` (DateTime, default current timestamp)
  - `user_id` (Integer, foreign key to User)
- Relationships:
  - **Many-to-One:** `user` (Order → User)
  - **Many-to-Many:** `products` (Order ↔ Products via association table)

### Product
- Columns:
  - `id` (Integer, primary key, auto-increment)
  - `product_name` (String, required)
  - `price` (Float/Decimal, required)
- Relationships:
  - **Many-to-Many:** `orders` (Product ↔ Orders via association table)

### Order_Product (Association Table)
- Columns:
  - `order_id` (Integer, foreign key to Order)
  - `product_id` (Integer, foreign key to Product)
- Notes:
  - Prevent duplicate product entries in the same order

---

## Marshmallow Schemas
- **UserSchema**
- **OrderSchema**
  - Include foreign keys: `include_fk = True` (to include `user_id`)
- **ProductSchema**
- Create instances for single and multiple objects:
  - `user_schema`, `users_schema`
  - `order_schema`, `orders_schema`
  - `product_schema`, `products_schema`

---

## CRUD Endpoints

### Users
- `GET /users` – Retrieve all users
- `GET /users/<id>` – Retrieve a user by ID
- `POST /users` – Create a new user
- `PUT /users/<id>` – Update a user by ID
- `DELETE /users/<id>` – Delete a user by ID

### Products
- `GET /products` – Retrieve all products
- `GET /products/<id>` – Retrieve a product by ID
- `POST /products` – Create a new product
- `PUT /products/<id>` – Update a product by ID
- `DELETE /products/<id>` – Delete a product by ID

### Orders
- `POST /orders` – Create a new order (requires user ID and order date)
- `PUT /orders/<order_id>/add_product/<product_id>` – Add a product to an order (prevent duplicates)
- `DELETE /orders/<order_id>/remove_product/<product_id>` – Remove a product from an order
- `GET /orders/user/<user_id>` – Get all orders for a user
- `GET /orders/<order_id>/products` – Get all products for an order
GET	/orders/<order_id>/products	Get all products for an order
