# models.py
from datetime import datetime
from sqlalchemy import Enum
from extensions import db

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role = db.Column(Enum('farmer', 'consumer', name='user_roles'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    products = db.relationship('Product', back_populates='farmer', lazy=True)


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=True)  # optional
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    farmer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    farmer = db.relationship('User', back_populates='products')

    __table_args__ = (
        db.UniqueConstraint('name', 'category', 'farmer_id', name='unique_product_per_farmer'),
        db.Index('idx_category', 'category'),
    )
