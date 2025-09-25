from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from sqlalchemy.orm import DeclarativeBase, relationship, Mapped, mapped_column
from marshmallow import ValidationError
from typing import List, Optional
from decimal import Decimal
from sqlalchemy import ForeignKey, Table, String, Column, select, DateTime, func, Numeric, UniqueConstraint

# Initialize Flask app
app = Flask(__name__)

# MySQL database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:$CJDYNCF6724JBD?@localhost/ecommerce_api'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Base Model
class Base(DeclarativeBase):
  pass

# Initialize SQLAlchemy and Marshmallow
db = SQLAlchemy(model_class=Base)
db.init_app(app)
ma = Marshmallow(app)

# ================= Models/Tables ================= #
class User(Base):
  __tablename__ = 'users'
  id: Mapped[int] = mapped_column(primary_key=True)
  name: Mapped[str] = mapped_column(String(100), nullable=False)
  address: Mapped[str] = mapped_column(String(300), nullable=False)
  email: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)

  # One-to-Many [user --> orders]
  orders: Mapped[List['Order']] = relationship(back_populates='user')

class Order(Base):
  __tablename__ = 'orders'
  id: Mapped[int] = mapped_column(primary_key=True)
  order_date: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())
  user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))

  # Many-to-One [orders --> users]
  user: Mapped['User'] = relationship(back_populates='orders')
  # Many-to-Many [orders --> products]
  products: Mapped[List['Product']] = relationship(secondary='order_product', back_populates='orders')

class Product(Base):
  __tablename__ = 'products'
  id: Mapped[int] = mapped_column(primary_key=True)
  product_name: Mapped[str] = mapped_column(String(100))
  price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

  # Many-to-Many [products --> orders]
  orders: Mapped[List['Order']] = relationship(secondary='order_product', back_populates='products')

# Association table
order_product = Table(
  'order_product',
  Base.metadata,
  Column('order_id', ForeignKey('orders.id'), primary_key=True),
  Column('product_id', ForeignKey('products.id'), primary_key=True)
)

# ================= Schemas ================= #
class UserSchema(ma.SQLAlchemyAutoSchema):
  class Meta:
    model = User

class OrderSchema(ma.SQLAlchemyAutoSchema):
  class Meta:
    model = Order
    include_fk = True

class ProductSchema(ma.SQLAlchemyAutoSchema):
  class Meta:
    model = Product

user_schema = UserSchema()
users_schema = UserSchema(many=True)
order_schema = OrderSchema()
orders_schema = OrderSchema(many=True)
product_schema = ProductSchema()
products_schema = ProductSchema(many=True)

# ================= Routes/Endpoints ================= #
# User Endpoints
  # GET /users: Retrieve all users
@app.route('/users', methods=['GET'])
def get_users():
  query = select(User)
  users = db.session.execute(query).scalars().all()
  return users_schema.jsonify(users), 200
  
  # GET /users/<id>: Retrieve a user by ID
@app.route('/users/<int:id>', methods=['GET'])
def get_user(id):
  user = db.session.get(User, id)
  return user_schema.jsonify(user), 200
  
  # POST /users: Create a new user
@app.route('/users', methods=['POST'])
def create_user():
  try:
    user_data = user_schema.load(request.json)
  except ValidationError as e:
    return jsonify(e.messages), 400
  new_user = User(name=user_data['name'], address=user_data['address'], email=user_data['email'])
  db.session.add(new_user)
  db.session.commit()
  return user_schema.jsonify(new_user), 201
  
  # PUT /users/<id>: Update a user by ID
@app.route('/users/<int:id>', methods=['PUT'])
def update_user(id):
  user = db.session.get(User, id)
  if not user:
    return jsonify({"message": "Invalid user ID"}), 400
  try:
    user_data = user_schema.load(request.json)
  except ValidationError as e:
    return jsonify(e.messages), 400
  user.name = user_data['name']
  user.address = user_data['address']
  user.email = user_data['email']
  db.session.commit()
  return user_schema.jsonify(user), 200
  
  # DELETE /users/<id>: Delete a user by ID
@app.route('/users/<int:id>', methods=['DELETE'])
def delete_user(id):
  user = db.session.get(User, id)
  if not user:
    return jsonify({"message": "Invalid user ID"}), 400
  db.session.delete(user)
  db.session.commit()
  return jsonify({"message": f"Successfully deleted User {id}."}), 200

# Product Endpoints
  # GET /products: Retrieve all products
@app.route('/products', methods=['GET'])
def get_products():
  query = select(Product)
  products = db.session.execute(query).scalars().all()
  return products_schema.jsonify(products), 200
  
  # GET /products/<id>: Retrieve a product by ID
@app.route('/products/<int:id>', methods=['GET'])
def get_product(id):
  product = db.session.get(Product, id)
  return product_schema.jsonify(product), 200
  
  # POST /products: Create a new product
@app.route('/products', methods=['POST'])
def create_product():
  try:
    product_data = product_schema.load(request.json)
  except ValidationError as e:
    return jsonify(e.messages), 400
  new_product = Product(product_name=product_data['product_name'], price=product_data['price'])
  db.session.add(new_product)
  db.session.commit()
  return product_schema.jsonify(new_product), 201
  
  # PUT /products/<id>: Update a product by ID
@app.route('/products/<int:id>', methods=['PUT'])
def update_product(id):
  product = db.session.get(Product, id)
  if not product:
    return jsonify({"message": "Invalid product ID"}), 400
  try:
    product_data = product_schema.load(request.json)
  except ValidationError as e:
    return jsonify(e.messages), 400
  product.product_name = product_data['product_name']
  product.price = product_data['price']
  db.session.commit()
  return product_schema.jsonify(product), 200
  
  # DELETE /products/<id>: Delete a product by ID
@app.route('/products/<int:id>', methods=['DELETE'])
def delete_product(id):
  product = db.session.get(Product, id)
  if not product:
    return jsonify({"message": "Invalid product ID"}), 400
  db.session.delete(product)
  db.session.commit()
  return jsonify({"message": f"Successfully deleted Product {id}."}), 200

# Order Endpoints
  # POST /orders: Create a new order (requires user ID and order date)
@app.route('/orders', methods=['POST'])
def create_order():
  try:
    order_data = order_schema.load(request.json)
  except ValidationError as e:
    return jsonify(e.messages), 400
  new_order = Order(order_date=order_data['order_date'], user_id=order_data['user_id'])
  db.session.add(new_order)
  db.session.commit()
  return order_schema.jsonify(new_order), 201
  
  # PUT /orders/<order_id>/add_product/<product_id>: Add a product to an order (prevent duplicates)
@app.route('/orders/<int:order_id>/add_product/<int:product_id>', methods=['PUT'])
def add_product(order_id, product_id):
  order = db.session.get(Order, order_id)
  product = db.session.get(Product, product_id)
  order.products.append(product)
  db.session.commit()
  return jsonify({"message": f"{product.product_name} has been added to Order {order.id}."}), 200
  
  # DELETE /orders/<order_id>/remove_product/<product_id>: Remove a product from an order
@app.route('/orders/<int:order_id>/remove_product/<int:product_id>', methods=['DELETE'])
def delete_product_from_order(order_id, product_id):
  try:
    order = db.session.get(Order, order_id)
    if not order:
      return jsonify({"message": "Invalid order ID"}), 400
    product = db.session.get(Product, product_id)
    if not product:
      return jsonify({"message": "Invalid product ID"}), 400
    if product in order.products:
      order.products.remove(product)
      db.session.commit()
      return jsonify({"message": f"Successfully removed Product {product_id} from Order {order_id}"}), 200
    else:
      return jsonify({"message": f"Product {product_id} is not in Order {order_id}"}), 404
  except ValidationError as e:
    return jsonify(e.messages), 400
  
  # GET /orders/user/<user_id>: Get all orders for a user
@app.route('/orders/user/<int:user_id>', methods=['GET'])
def get_orders_by_user(user_id):
  try:
    orders = db.session.execute(select(Order).filter_by(user_id=user_id)).scalars().all()
    if not orders:
      return jsonify({"message": f"No orders found for User {user_id}."}), 404
    return orders_schema.jsonify(orders), 200
  except ValidationError as e:
    return jsonify(e.messages), 400
  
  # GET /orders/<order_id>/products: Get all products for an order
@app.route('/orders/<int:order_id>/products', methods=['GET'])
def get_products_by_order(order_id):
  try:
    order = db.session.get(Order, order_id)
    if not order:
      return jsonify({"message": f"Order {order_id} not found."}), 404
    products = order.products
    if not products:
      return jsonify({"message": f"No products found for Order {order_id}."}), 404  
    return products_schema.jsonify(products), 200
  except ValidationError as e:
    return jsonify(e.messages), 400

if __name__ == '__main__':

  with app.app_context():
    db.create_all()
  
  app.run(debug=True)