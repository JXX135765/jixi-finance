from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from models import db, User, Store, ProductData, RevenueData, ExpenseData, CostData
from datetime import datetime
import json

# 创建蓝图
auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')
stores_bp = Blueprint('stores', __name__, url_prefix='/api/stores')
products_bp = Blueprint('products', __name__, url_prefix='/api/products')
revenue_bp = Blueprint('revenue', __name__, url_prefix='/api/revenue')
expenses_bp = Blueprint('expenses', __name__, url_prefix='/api/expenses')
costs_bp = Blueprint('costs', __name__, url_prefix='/api/costs')

# ===== 认证路由 =====
@auth_bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    data = request.get_json()

    if not data or not data.get('username') or not data.get('password') or not data.get('email'):
        return jsonify({'error': '缺少必要字段'}), 400

    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': '用户名已存在'}), 409

    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': '邮箱已被注册'}), 409

    user = User(username=data['username'], email=data['email'])
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()

    return jsonify({'message': '注册成功', 'user': user.to_dict()}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()

    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': '缺少用户名或密码'}), 400

    user = User.query.filter_by(username=data['username']).first()

    if not user or not user.check_password(data['password']):
        return jsonify({'error': '用户名或密码错误'}), 401

    access_token = create_access_token(identity=user.id)
    return jsonify({
        'message': '登录成功',
        'access_token': access_token,
        'user': user.to_dict()
    }), 200

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """获取当前用户信息"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': '用户不存在'}), 404

    return jsonify(user.to_dict()), 200

# ===== 门店管理路由 =====
@stores_bp.route('', methods=['GET'])
@jwt_required()
def get_stores():
    """获取用户的所有门店"""
    user_id = get_jwt_identity()
    stores = Store.query.filter_by(user_id=user_id).all()
    return jsonify([store.to_dict() for store in stores]), 200

@stores_bp.route('', methods=['POST'])
@jwt_required()
def create_store():
    """创建新门店"""
    user_id = get_jwt_identity()
    data = request.get_json()

    if not data or not data.get('name'):
        return jsonify({'error': '缺少门店名称'}), 400

    store = Store(
        user_id=user_id,
        name=data['name'],
        location=data.get('location', ''),
        rent=data.get('rent', 5000),
        utility=data.get('utility', 1000),
        labor=data.get('labor', 8000)
    )
    db.session.add(store)
    db.session.commit()

    return jsonify({'message': '门店创建成功', 'store': store.to_dict()}), 201

@stores_bp.route('/<int:store_id>', methods=['PUT'])
@jwt_required()
def update_store(store_id):
    """更新门店信息"""
    user_id = get_jwt_identity()
    store = Store.query.filter_by(id=store_id, user_id=user_id).first()

    if not store:
        return jsonify({'error': '门店不存在'}), 404

    data = request.get_json()
    if data.get('name'):
        store.name = data['name']
    if data.get('location'):
        store.location = data['location']
    if 'rent' in data:
        store.rent = data['rent']
    if 'utility' in data:
        store.utility = data['utility']
    if 'labor' in data:
        store.labor = data['labor']

    db.session.commit()
    return jsonify({'message': '门店更新成功', 'store': store.to_dict()}), 200

@stores_bp.route('/<int:store_id>', methods=['DELETE'])
@jwt_required()
def delete_store(store_id):
    """删除门店"""
    user_id = get_jwt_identity()
    store = Store.query.filter_by(id=store_id, user_id=user_id).first()

    if not store:
        return jsonify({'error': '门店不存在'}), 404

    db.session.delete(store)
    db.session.commit()
    return jsonify({'message': '门店删除成功'}), 200

# ===== 菜品数据路由 =====
@products_bp.route('', methods=['GET'])
@jwt_required()
def get_products():
    """获取菜品数据"""
    user_id = get_jwt_identity()
    store_id = request.args.get('store_id')

    query = ProductData.query.filter_by(user_id=user_id)
    if store_id:
        query = query.filter_by(store_id=store_id)

    products = query.all()
    return jsonify([product.to_dict() for product in products]), 200

@products_bp.route('', methods=['POST'])
@jwt_required()
def create_product():
    """创建菜品数据"""
    user_id = get_jwt_identity()
    data = request.get_json()

    if not all(k in data for k in ['store_id', 'period', 'product_name', 'quantity', 'price', 'unit_cost']):
        return jsonify({'error': '缺少必要字段'}), 400

    product = ProductData(
        user_id=user_id,
        store_id=data['store_id'],
        period=data['period'],
        product_name=data['product_name'],
        quantity=data['quantity'],
        price=data['price'],
        unit_cost=data['unit_cost']
    )
    db.session.add(product)
    db.session.commit()

    return jsonify({'message': '菜品数据创建成功', 'product': product.to_dict()}), 201

@products_bp.route('/batch', methods=['POST'])
@jwt_required()
def batch_create_products():
    """批量创建菜品数据"""
    user_id = get_jwt_identity()
    data = request.get_json()

    if not isinstance(data, list):
        return jsonify({'error': '数据应为数组'}), 400

    products = []
    for item in data:
        if not all(k in item for k in ['store_id', 'period', 'product_name', 'quantity', 'price', 'unit_cost']):
            return jsonify({'error': '缺少必要字段'}), 400

        product = ProductData(
            user_id=user_id,
            store_id=item['store_id'],
            period=item['period'],
            product_name=item['product_name'],
            quantity=item['quantity'],
            price=item['price'],
            unit_cost=item['unit_cost']
        )
        products.append(product)

    db.session.add_all(products)
    db.session.commit()

    return jsonify({'message': f'成功创建{len(products)}条菜品数据'}), 201

# ===== 收入数据路由 =====
@revenue_bp.route('', methods=['GET'])
@jwt_required()
def get_revenues():
    """获取收入数据"""
    user_id = get_jwt_identity()
    store_id = request.args.get('store_id')

    query = RevenueData.query.filter_by(user_id=user_id)
    if store_id:
        query = query.filter_by(store_id=store_id)

    revenues = query.all()
    return jsonify([revenue.to_dict() for revenue in revenues]), 200

@revenue_bp.route('', methods=['POST'])
@jwt_required()
def create_revenue():
    """创建收入数据"""
    user_id = get_jwt_identity()
    data = request.get_json()

    if not all(k in data for k in ['store_id', 'date', 'data']):
        return jsonify({'error': '缺少必要字段'}), 400

    revenue = RevenueData(
        user_id=user_id,
        store_id=data['store_id'],
        date=datetime.strptime(data['date'], '%Y-%m-%d').date(),
        revenue_data=data['data']
    )
    db.session.add(revenue)
    db.session.commit()

    return jsonify({'message': '收入数据创建成功', 'revenue': revenue.to_dict()}), 201

@revenue_bp.route('/batch', methods=['POST'])
@jwt_required()
def batch_create_revenues():
    """批量创建收入数据"""
    user_id = get_jwt_identity()
    data = request.get_json()

    if not isinstance(data, list):
        return jsonify({'error': '数据应为数组'}), 400

    revenues = []
    for item in data:
        if not all(k in item for k in ['store_id', 'date', 'data']):
            return jsonify({'error': '缺少必要字段'}), 400

        revenue = RevenueData(
            user_id=user_id,
            store_id=item['store_id'],
            date=datetime.strptime(item['date'], '%Y-%m-%d').date(),
            revenue_data=item['data']
        )
        revenues.append(revenue)

    db.session.add_all(revenues)
    db.session.commit()

    return jsonify({'message': f'成功创建{len(revenues)}条收入数据'}), 201

# ===== 费用数据路由 =====
@expenses_bp.route('', methods=['GET'])
@jwt_required()
def get_expenses():
    """获取费用数据"""
    user_id = get_jwt_identity()
    store_id = request.args.get('store_id')

    query = ExpenseData.query.filter_by(user_id=user_id)
    if store_id:
        query = query.filter_by(store_id=store_id)

    expenses = query.all()
    return jsonify([expense.to_dict() for expense in expenses]), 200

@expenses_bp.route('', methods=['POST'])
@jwt_required()
def create_expense():
    """创建费用数据"""
    user_id = get_jwt_identity()
    data = request.get_json()

    if not all(k in data for k in ['store_id', 'period', 'category', 'expense_name', 'amount', 'expense_type']):
        return jsonify({'error': '缺少必要字段'}), 400

    expense = ExpenseData(
        user_id=user_id,
        store_id=data['store_id'],
        period=data['period'],
        category=data['category'],
        expense_name=data['expense_name'],
        amount=data['amount'],
        expense_type=data['expense_type']
    )
    db.session.add(expense)
    db.session.commit()

    return jsonify({'message': '费用数据创建成功', 'expense': expense.to_dict()}), 201

# ===== 成本数据路由 =====
@costs_bp.route('', methods=['GET'])
@jwt_required()
def get_costs():
    """获取成本数据"""
    user_id = get_jwt_identity()
    store_id = request.args.get('store_id')

    query = CostData.query.filter_by(user_id=user_id)
    if store_id:
        query = query.filter_by(store_id=store_id)

    costs = query.all()
    return jsonify([cost.to_dict() for cost in costs]), 200

@costs_bp.route('', methods=['POST'])
@jwt_required()
def create_cost():
    """创建成本数据"""
    user_id = get_jwt_identity()
    data = request.get_json()

    if not all(k in data for k in ['store_id', 'period', 'total_revenue', 'material_cost', 'fixed_cost', 'variable_cost', 'total_cost']):
        return jsonify({'error': '缺少必要字段'}), 400

    cost = CostData(
        user_id=user_id,
        store_id=data['store_id'],
        period=data['period'],
        total_revenue=data['total_revenue'],
        material_cost=data['material_cost'],
        fixed_cost=data['fixed_cost'],
        variable_cost=data['variable_cost'],
        total_cost=data['total_cost']
    )
    db.session.add(cost)
    db.session.commit()

    return jsonify({'message': '成本数据创建成功', 'cost': cost.to_dict()}), 201
