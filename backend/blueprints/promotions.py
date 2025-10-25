from flask import Blueprint, jsonify, request
from models import db, Promotion, Book, BookPromotion, PromotionType
from .auth import token_required
from datetime import datetime, timezone
import json

# 创建蓝图
promotions_bp = Blueprint('promotions', __name__)

# 获取所有促销策略
@promotions_bp.route('/api/promotions', methods=['GET'])
def get_promotions():
    promotions = Promotion.query.all()
    result = []
    
    for promotion in promotions:
        result.append({
            'id': promotion.id,
            'name': promotion.name,
            'description': promotion.description,
            'type': promotion.type.value,
            'value': promotion.value,
            'create_time': promotion.create_time.isoformat()
        })
    
    return jsonify(result), 200

# 创建新的促销策略
@promotions_bp.route('/api/promotions', methods=['POST'])
@token_required
def create_promotion(current_user):
    # 检查是否是管理员
    if not current_user.admin:
        return jsonify({'message': '只有管理员可以创建促销策略'}), 403
    
    data = request.get_json()
    
    # 验证必要字段
    if not all(k in data for k in ('name', 'type', 'value')):
        return jsonify({'message': '缺少必要字段'}), 400
    
    # 验证促销类型
    try:
        promotion_type = PromotionType(data['type'])
    except ValueError:
        return jsonify({'message': f'无效的促销类型，可选值: {[t.value for t in PromotionType]}'}), 400
    
    # 创建促销策略
    new_promotion = Promotion(
        name=data['name'],
        description=data.get('description', ''),
        type=promotion_type,
        value=data['value']
    )
    
    db.session.add(new_promotion)
    db.session.commit()
    
    return jsonify({
        'id': new_promotion.id,
        'name': new_promotion.name,
        'description': new_promotion.description,
        'type': new_promotion.type.value,
        'value': new_promotion.value,
        'create_time': new_promotion.create_time.isoformat()
    }), 201

# 直接为图书创建促销（简化版）
@promotions_bp.route('/api/books/<int:book_id>/promotions', methods=['POST'])
@token_required
def create_book_promotion(current_user, book_id):
    # 检查是否是管理员
    if not current_user.admin:
        return jsonify({'message': '只有管理员可以为图书添加促销策略'}), 403
    
    # 检查图书是否存在
    book = Book.query.get_or_404(book_id)
    
    data = request.get_json()
    
    # 验证必要字段
    if not all(k in data for k in ('name', 'type', 'value', 'start_time', 'end_time')):
        return jsonify({'message': '缺少必要字段: name, type, value, start_time, end_time'}), 400
    
    # 验证促销类型
    try:
        promotion_type = PromotionType(data['type'])
    except ValueError:
        return jsonify({'message': f'无效的促销类型，可选值: {[t.value for t in PromotionType]}'}), 400
    
    # 解析日期时间
    try:
        start_time = datetime.fromisoformat(data['start_time'].replace('Z', '+00:00'))
        end_time = datetime.fromisoformat(data['end_time'].replace('Z', '+00:00'))
    except ValueError:
        return jsonify({'message': '无效的日期时间格式，请使用ISO格式 (YYYY-MM-DDTHH:MM:SS)'}), 400
    
    # 验证结束时间是否晚于开始时间
    if end_time <= start_time:
        return jsonify({'message': '结束时间必须晚于开始时间'}), 400
    
    # 停用该图书的其他促销策略
    BookPromotion.query.filter_by(book_id=book_id, is_active=True).update({'is_active': False})
    
    # 创建促销策略
    new_promotion = Promotion(
        name=data['name'],
        description=data.get('description', ''),
        type=promotion_type,
        value=data['value']
    )
    
    db.session.add(new_promotion)
    db.session.flush()  # 获取新创建的促销策略ID
    
    # 创建图书促销关联
    book_promotion = BookPromotion(
        book_id=book_id,
        promotion_id=new_promotion.id,
        start_time=start_time,
        end_time=end_time,
        is_active=True
    )
    
    db.session.add(book_promotion)
    db.session.commit()
    
    return jsonify({
        'id': book_promotion.id,
        'book_id': book_promotion.book_id,
        'promotion': {
            'id': new_promotion.id,
            'name': new_promotion.name,
            'description': new_promotion.description,
            'type': new_promotion.type.value,
            'value': new_promotion.value
        },
        'start_time': book_promotion.start_time.isoformat(),
        'end_time': book_promotion.end_time.isoformat(),
        'is_active': book_promotion.is_active,
        'create_time': book_promotion.create_time.isoformat()
    }), 201

# 获取图书的所有促销策略
@promotions_bp.route('/api/books/<int:book_id>/promotions', methods=['GET'])
def get_book_promotions(book_id):
    # 检查图书是否存在
    Book.query.get_or_404(book_id)
    
    # 获取图书的所有促销策略
    book_promotions = BookPromotion.query.filter_by(book_id=book_id).all()
    result = []
    
    for bp in book_promotions:
        promotion = bp.promotion
        result.append({
            'id': bp.id,
            'promotion': {
                'id': promotion.id,
                'name': promotion.name,
                'description': promotion.description,
                'type': promotion.type.value,
                'value': promotion.value
            },
            'start_time': bp.start_time.isoformat(),
            'end_time': bp.end_time.isoformat(),
            'is_active': bp.is_active,
            'create_time': bp.create_time.isoformat()
        })
    print(result)
    
    return jsonify(result), 200

# 更新图书促销策略
@promotions_bp.route('/api/books/<int:book_id>/promotions/<int:promotion_id>', methods=['PUT'])
@token_required
def update_book_promotion(current_user, book_id, promotion_id):
    # 检查是否是管理员
    if not current_user.admin:
        return jsonify({'message': '只有管理员可以更新图书的促销策略'}), 403
    
    # 检查图书是否存在
    Book.query.get_or_404(book_id)
    
    # 查找图书促销关联
    book_promotion = BookPromotion.query.filter_by(
        id=promotion_id,
        book_id=book_id
    ).first_or_404()
    
    data = request.get_json()
    
    # 更新促销策略信息
    promotion = book_promotion.promotion
    if 'name' in data:
        promotion.name = data['name']
    if 'description' in data:
        promotion.description = data['description']
    if 'type' in data:
        try:
            promotion.type = PromotionType(data['type'])
        except ValueError:
            return jsonify({'message': f'无效的促销类型，可选值: {[t.value for t in PromotionType]}'}), 400
    if 'value' in data:
        promotion.value = data['value']
    
    # 更新时间信息
    if 'start_time' in data:
        try:
            book_promotion.start_time = datetime.fromisoformat(data['start_time'].replace('Z', '+00:00'))
        except ValueError:
            return jsonify({'message': '无效的开始时间格式'}), 400
    
    if 'end_time' in data:
        try:
            book_promotion.end_time = datetime.fromisoformat(data['end_time'].replace('Z', '+00:00'))
        except ValueError:
            return jsonify({'message': '无效的结束时间格式'}), 400
    
    # 验证结束时间是否晚于开始时间
    if book_promotion.end_time <= book_promotion.start_time:
        return jsonify({'message': '结束时间必须晚于开始时间'}), 400
    
    db.session.commit()
    
    return jsonify({
        'id': book_promotion.id,
        'book_id': book_promotion.book_id,
        'promotion': {
            'id': promotion.id,
            'name': promotion.name,
            'description': promotion.description,
            'type': promotion.type.value,
            'value': promotion.value
        },
        'start_time': book_promotion.start_time.isoformat(),
        'end_time': book_promotion.end_time.isoformat(),
        'is_active': book_promotion.is_active,
        'create_time': book_promotion.create_time.isoformat()
    }), 200

# 停用图书的促销策略
@promotions_bp.route('/api/books/<int:book_id>/promotions/<int:promotion_id>/deactivate', methods=['POST'])
@token_required
def deactivate_book_promotion(current_user, book_id, promotion_id):
    # 检查是否是管理员
    if not current_user.admin:
        return jsonify({'message': '只有管理员可以停用图书的促销策略'}), 403
    
    # 检查图书是否存在
    Book.query.get_or_404(book_id)
    
    # 查找图书促销关联
    book_promotion = BookPromotion.query.filter_by(
        id=promotion_id,
        book_id=book_id
    ).first_or_404()
    
    # 停用促销策略
    book_promotion.is_active = False
    db.session.commit()
    
    return jsonify({'message': '促销策略已停用'}), 200