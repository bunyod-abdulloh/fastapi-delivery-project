from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy_utils import ChoiceType

from database import Base


class User(Base):
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    username = Column(String(25), unique=True)
    email = Column(String(70), unique=True)
    password = Column(Text)
    is_active = Column(Boolean, default=False)
    is_staff = Column(Boolean, default=False)

    orders = relationship("Order", back_populates="user")


    def __repr__(self):
        return f"<User {self.username}>"

class Order(Base):
    __tablename__ = "orders"
    ORDER_STATUS_CHOICES = (
        ("PENDING", "Pending"),
        ("IN_TRANSIT", "In_transit"),
        ("DELIVERED", "Delivered"),
    )
    id = Column(Integer, primary_key=True)
    quantity = Column(Integer, nullable=False)
    status = Column(ChoiceType(choices=ORDER_STATUS_CHOICES), default="PENDING")
    order_price = Column(Integer)
    user_id = Column(Integer, ForeignKey("user.id"))
    product_id = Column(Integer, ForeignKey("product.id"))

    user = relationship("User", back_populates="orders")
    product = relationship("Product", back_populates="orders")

    def __repr__(self):
        return f"<Order {self.id}>"

class Product(Base):
    __tablename__ = "product"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True)
    price = Column(Integer)
    orders = relationship("Order", back_populates="product")

    def __repr__(self):
        return f"<Product {self.name}>"
