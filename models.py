from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import json

db = SQLAlchemy()

class User(db.Model):
    """用户模型"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关系
    stores = db.relationship('Store', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    products = db.relationship('ProductData', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    revenues = db.relationship('RevenueData', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    expenses = db.relationship('ExpenseData', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    costs = db.relationship('CostData', backref='user', lazy='dynamic', cascade='all, delete-orphan')

    def set_password(self, password):
        """设置密码"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat()
        }

class Store(db.Model):
    """门店模型"""
    __tablename__ = 'stores'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(255))
    rent = db.Column(db.Float, default=5000)  # 租金
    utility = db.Column(db.Float, default=1000)  # 水电费
    labor = db.Column(db.Float, default=8000)  # 人工费用
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关系
    products = db.relationship('ProductData', backref='store', lazy='dynamic', cascade='all, delete-orphan')
    revenues = db.relationship('RevenueData', backref='store', lazy='dynamic', cascade='all, delete-orphan')
    expenses = db.relationship('ExpenseData', backref='store', lazy='dynamic', cascade='all, delete-orphan')
    costs = db.relationship('CostData', backref='store', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'location': self.location,
            'rent': self.rent,
            'utility': self.utility,
            'labor': self.labor
        }

class ProductData(db.Model):
    """菜品数据"""
    __tablename__ = 'product_data'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    store_id = db.Column(db.Integer, db.ForeignKey('stores.id'), nullable=False, index=True)
    period = db.Column(db.String(20), nullable=False)  # 时间周期 YYYY-MM
    product_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Float, nullable=False)  # 销量(份)
    price = db.Column(db.Float, nullable=False)  # 单价(元)
    unit_cost = db.Column(db.Float, nullable=False)  # 原料成本(元)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'store_id': self.store_id,
            'period': self.period,
            'product_name': self.product_name,
            'quantity': self.quantity,
            'price': self.price,
            'unit_cost': self.unit_cost
        }

class RevenueData(db.Model):
    """收入数据"""
    __tablename__ = 'revenue_data'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    store_id = db.Column(db.Integer, db.ForeignKey('stores.id'), nullable=False, index=True)
    date = db.Column(db.Date, nullable=False)
    revenue_data = db.Column(db.JSON, nullable=False)  # {菜品名称: 销售额}
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'store_id': self.store_id,
            'date': self.date.isoformat(),
            'data': self.revenue_data
        }

class ExpenseData(db.Model):
    """费用数据"""
    __tablename__ = 'expense_data'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    store_id = db.Column(db.Integer, db.ForeignKey('stores.id'), nullable=False, index=True)
    period = db.Column(db.String(20), nullable=False)  # YYYY-MM
    category = db.Column(db.String(50), nullable=False)  # 固定费用/变动费用
    expense_name = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    expense_type = db.Column(db.String(20), nullable=False)  # 固定/变动
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'store_id': self.store_id,
            'period': self.period,
            'category': self.category,
            'expense_name': self.expense_name,
            'amount': self.amount,
            'expense_type': self.expense_type
        }

class CostData(db.Model):
    """成本汇总数据"""
    __tablename__ = 'cost_data'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    store_id = db.Column(db.Integer, db.ForeignKey('stores.id'), nullable=False, index=True)
    period = db.Column(db.String(20), nullable=False)  # YYYY-MM
    total_revenue = db.Column(db.Float, nullable=False)
    material_cost = db.Column(db.Float, nullable=False)
    fixed_cost = db.Column(db.Float, nullable=False)
    variable_cost = db.Column(db.Float, nullable=False)
    total_cost = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'store_id': self.store_id,
            'period': self.period,
            'total_revenue': self.total_revenue,
            'material_cost': self.material_cost,
            'fixed_cost': self.fixed_cost,
            'variable_cost': self.variable_cost,
            'total_cost': self.total_cost
        }
