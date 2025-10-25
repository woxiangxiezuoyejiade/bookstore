from flask import Blueprint, request, jsonify
from models import db, Address
from .auth import token_required
from sqlalchemy import func

# 创建蓝图
addresses_bp = Blueprint('addresses', __name__)

# 获取用户地址列表
@addresses_bp.route('/api/addresses', methods=['GET'])
@token_required
def get_addresses(current_user):
    addresses = Address.query.filter_by(user_id=current_user.id).order_by(Address.is_default.desc(), Address.create_time.desc()).all()
    result = []
    
    for address in addresses:
        result.append({
            'id': address.id,
            'recipient_name': address.recipient_name,
            'phone': address.phone,
            'province': address.province,
            'city': address.city,
            'district': address.district,
            'detailed_address': address.detailed_address,
            'postal_code': address.postal_code,
            'is_default': address.is_default,
            'full_address': address.full_address,
            'create_time': address.create_time.strftime('%Y-%m-%d %H:%M:%S')
        })
    print(result)
    
    return jsonify(result), 200

# 添加新地址
@addresses_bp.route('/api/addresses', methods=['POST'])
@token_required
def add_address(current_user):
    data = request.get_json()
    
    # 验证必填字段
    required_fields = ['recipient_name', 'phone', 'province', 'city', 'district', 'detailed_address']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'message': f'{field} 是必填字段！'}), 400
    
    # 检查地址数量限制（最多5个）
    address_count = Address.query.filter_by(user_id=current_user.id).count()
    if address_count >= 5:
        return jsonify({'message': '最多只能添加5个地址！'}), 400
    
    # 如果是第一个地址或者设置为默认地址
    is_default = data.get('is_default', False) or address_count == 0
    
    # 如果设置为默认地址，需要将其他地址的默认状态取消
    if is_default:
        Address.query.filter_by(user_id=current_user.id, is_default=True).update({'is_default': False})
    
    # 创建新地址
    new_address = Address(
        user_id=current_user.id,
        recipient_name=data['recipient_name'],
        phone=data['phone'],
        province=data['province'],
        city=data['city'],
        district=data['district'],
        detailed_address=data['detailed_address'],
        postal_code=data.get('postal_code', ''),
        is_default=is_default
    )
    
    db.session.add(new_address)
    db.session.commit()
    
    return jsonify({
        'message': '地址添加成功！',
        'address_id': new_address.id
    }), 201

# 更新地址
@addresses_bp.route('/api/addresses/<int:address_id>', methods=['PUT'])
@token_required
def update_address(current_user, address_id):
    address = Address.query.filter_by(id=address_id, user_id=current_user.id).first_or_404()
    data = request.get_json()
    
    # 验证必填字段
    required_fields = ['recipient_name', 'phone', 'province', 'city', 'district', 'detailed_address']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'message': f'{field} 是必填字段！'}), 400
    
    # 如果设置为默认地址，需要将其他地址的默认状态取消
    if data.get('is_default', False):
        Address.query.filter_by(user_id=current_user.id, is_default=True).update({'is_default': False})
    
    # 更新地址信息
    address.recipient_name = data['recipient_name']
    address.phone = data['phone']
    address.province = data['province']
    address.city = data['city']
    address.district = data['district']
    address.detailed_address = data['detailed_address']
    address.postal_code = data.get('postal_code', '')
    address.is_default = data.get('is_default', False)
    
    db.session.commit()
    
    return jsonify({'message': '地址更新成功！'}), 200

# 删除地址
@addresses_bp.route('/api/addresses/<int:address_id>', methods=['DELETE'])
@token_required
def delete_address(current_user, address_id):
    address = Address.query.filter_by(id=address_id, user_id=current_user.id).first_or_404()
    
    # 如果删除的是默认地址，需要设置另一个地址为默认地址
    if address.is_default:
        other_address = Address.query.filter(
            Address.user_id == current_user.id,
            Address.id != address_id
        ).first()
        if other_address:
            other_address.is_default = True
    
    db.session.delete(address)
    db.session.commit()
    
    return jsonify({'message': '地址删除成功！'}), 200

# 设置默认地址
@addresses_bp.route('/api/addresses/<int:address_id>/set-default', methods=['PUT'])
@token_required
def set_default_address(current_user, address_id):
    address = Address.query.filter_by(id=address_id, user_id=current_user.id).first_or_404()
    
    # 将其他地址的默认状态取消
    Address.query.filter_by(user_id=current_user.id, is_default=True).update({'is_default': False})
    
    # 设置当前地址为默认地址
    address.is_default = True
    db.session.commit()
    
    return jsonify({'message': '默认地址设置成功！'}), 200