from flask import Blueprint, request, jsonify, current_app
from models import db, User
import jwt
from datetime import datetime, timedelta
from functools import wraps

# 创建蓝图
auth_bp = Blueprint('auth', __name__)

# JWT装饰器
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'message': '缺少访问令牌！'}), 401
        
        try:
            # 移除 'Bearer ' 前缀
            if token.startswith('Bearer '):
                token = token[7:]
            
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = User.query.get(data['user_id'])
            
            if not current_user:
                return jsonify({'message': '用户不存在！'}), 401
                
        except jwt.ExpiredSignatureError:
            return jsonify({'message': '令牌已过期！'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': '令牌无效！'}), 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated

# 管理员权限装饰器
def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'message': '缺少访问令牌！'}), 401
        
        try:
            if token.startswith('Bearer '):
                token = token[7:]
            
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = User.query.get(data['user_id'])
            
            if not current_user:
                return jsonify({'message': '用户不存在！'}), 401
            
            if not current_user.admin:
                return jsonify({'message': '需要管理员权限！'}), 403
                
        except jwt.ExpiredSignatureError:
            return jsonify({'message': '令牌已过期！'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': '令牌无效！'}), 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated

# 用户注册
@auth_bp.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        if not data or not data.get('username') or not data.get('email') or not data.get('password'):
            return jsonify({'message': '请提供完整的注册信息！'}), 400
        
        username = data['username'].strip()
        email = data['email'].strip().lower()
        password = data['password']
        
        # 验证输入
        if len(username) < 3:
            return jsonify({'message': '用户名至少需要3个字符！'}), 400
        
        if len(password) < 6:
            return jsonify({'message': '密码至少需要6个字符！'}), 400
        
        # 检查用户名和邮箱是否已存在
        if User.query.filter_by(username=username).first():
            return jsonify({'message': '用户名已存在！'}), 400
        
        if User.query.filter_by(email=email).first():
            return jsonify({'message': '邮箱已被注册！'}), 400
        
        # 创建新用户
        new_user = User(
            username=username, 
            email=email, 
            password=password,  # 在实际项目中应该加密密码
            admin=False  # 默认为普通用户
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        return jsonify({
            'message': '注册成功！',
            'user': {
                'id': new_user.id,
                'username': new_user.username,
                'email': new_user.email,
                'admin': new_user.admin
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'注册失败：{str(e)}'}), 500

# 用户登录
@auth_bp.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        if not data or not data.get('username') or not data.get('password'):
            return jsonify({'message': '请提供用户名和密码！'}), 400
        
        username = data['username'].strip()
        password = data['password']
        
        user = User.query.filter_by(username=username).first()
        
        if not user or user.password != password:
            return jsonify({'message': '用户名或密码错误！'}), 401
        
        # 生成JWT令牌
        token = jwt.encode({
            'user_id': user.id,
            'username': user.username,
            'admin': user.admin,
            'exp': datetime.utcnow() + timedelta(hours=24)
        }, current_app.config['SECRET_KEY'], algorithm='HS256')
        
        return jsonify({
            'message': '登录成功！',
            'token': token,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'admin': user.admin
            }
        }), 200
        
    except Exception as e:
        return jsonify({'message': f'登录失败：{str(e)}'}), 500

# 用户登出
@auth_bp.route('/api/logout', methods=['POST'])
@token_required
def logout(current_user):
    # 在实际项目中，可以将token加入黑名单
    # 这里只是简单返回成功消息
    return jsonify({'message': '登出成功！'}), 200

# 获取当前用户信息
@auth_bp.route('/api/user', methods=['GET'])
@token_required
def get_current_user(current_user):
    return jsonify({
        'id': current_user.id,
        'username': current_user.username,
        'email': current_user.email,
        'admin': current_user.admin,
        'created_at': current_user.created_at.isoformat() if hasattr(current_user, 'created_at') else None
    }), 200

# 更新用户信息
@auth_bp.route('/api/user', methods=['PUT'])
@token_required
def update_user(current_user):
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'message': '请提供更新数据！'}), 400
        
        # 更新邮箱
        if 'email' in data:
            email = data['email'].strip().lower()
            # 检查邮箱是否已被其他用户使用
            existing_user = User.query.filter_by(email=email).first()
            if existing_user and existing_user.id != current_user.id:
                return jsonify({'message': '邮箱已被其他用户使用！'}), 400
            current_user.email = email
        
        # 更新密码
        if 'password' in data:
            password = data['password']
            if len(password) < 6:
                return jsonify({'message': '密码至少需要6个字符！'}), 400
            current_user.password = password
        
        db.session.commit()
        
        return jsonify({
            'message': '用户信息更新成功！',
            'user': {
                'id': current_user.id,
                'username': current_user.username,
                'email': current_user.email,
                'admin': current_user.admin
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'更新失败：{str(e)}'}), 500


