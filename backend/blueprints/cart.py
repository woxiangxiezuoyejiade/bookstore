from flask import Blueprint, request, jsonify
from models import db, Book, CartItem
from .auth import token_required

# 创建蓝图
cart_bp = Blueprint('cart', __name__)

# 获取用户购物车
@cart_bp.route('/api/cart', methods=['GET'])
@token_required
def get_cart(current_user):
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    result = []
    
    for item in cart_items:
        book = Book.query.get(item.book_id)
        if book:  # 确保书籍存在
            result.append({
                'id': item.id,
                'book_id': item.book_id,
                'title': book.title,
                'author': book.author,
                'price': float(book.promotion_price if book.promotion_price else book.price),
                'original_price': float(book.price),
                'quantity': item.quantity,
                'stock': book.stock,  # 添加库存信息
                'image_url': book.image_url if hasattr(book, 'image_url') else None,
                'subtotal': float((book.promotion_price if book.promotion_price else book.price) * item.quantity)
            })
    
    return jsonify(result), 200

# 添加商品到购物车
@cart_bp.route('/api/cart/add', methods=['POST'])
@token_required
def add_to_cart(current_user):
    try:
        data = request.get_json()
        
        if not data or not data.get('book_id') or not data.get('quantity'):
            return jsonify({'message': '请提供完整的商品信息！'}), 400
        
        book_id = data['book_id']
        quantity = data['quantity']
        
        book = Book.query.get(book_id)
        if not book:
            return jsonify({'message': '商品不存在！'}), 404
        
        # 检查库存
        if book.stock < quantity:
            return jsonify({'message': f'库存不足！当前库存：{book.stock}'}), 400
        
        # 检查购物车中是否已有该商品
        cart_item = CartItem.query.filter_by(user_id=current_user.id, book_id=book_id).first()
        
        if cart_item:
            # 检查总数量是否超过库存
            total_quantity = cart_item.quantity + quantity
            if book.stock < total_quantity:
                return jsonify({'message': f'库存不足！当前库存：{book.stock}，购物车已有：{cart_item.quantity}'}), 400
            
            # 更新数量
            cart_item.quantity = total_quantity
        else:
            # 添加新商品到购物车
            cart_item = CartItem(user_id=current_user.id, book_id=book_id, quantity=quantity)
            db.session.add(cart_item)
        
        # 减少库存
        book.stock -= quantity
        
        db.session.commit()
        
        return jsonify({
            'message': '商品已添加到购物车！',
            'remaining_stock': book.stock
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'添加失败：{str(e)}'}), 500

# 更新购物车商品数量
@cart_bp.route('/api/cart/update/<int:item_id>', methods=['PUT'])
@token_required
def update_cart_item(current_user, item_id):
    try:
        data = request.get_json()
        
        if not data or 'quantity' not in data:
            return jsonify({'message': '请提供商品数量！'}), 400
        
        new_quantity = data['quantity']
        
        cart_item = CartItem.query.filter_by(id=item_id, user_id=current_user.id).first()
        if not cart_item:
            return jsonify({'message': '购物车商品不存在！'}), 404
        
        book = Book.query.get(cart_item.book_id)
        if not book:
            return jsonify({'message': '商品不存在！'}), 404
        
        # 计算库存变化
        quantity_diff = new_quantity - cart_item.quantity
        
        # 如果增加数量，检查库存
        if quantity_diff > 0 and book.stock < quantity_diff:
            return jsonify({'message': f'库存不足！当前库存：{book.stock}'}), 400
        
        # 更新库存
        book.stock -= quantity_diff
        
        # 更新购物车数量
        cart_item.quantity = new_quantity
        
        db.session.commit()
        
        return jsonify({
            'message': '购物车已更新！',
            'remaining_stock': book.stock
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'更新失败：{str(e)}'}), 500

# 从购物车中删除商品
@cart_bp.route('/api/cart/remove/<int:item_id>', methods=['DELETE'])
@token_required
def remove_from_cart(current_user, item_id):
    try:
        # 检查是否需要恢复库存（默认为True，结算时为False）
        restore_stock = request.args.get('restore_stock', 'true').lower() == 'true'
        
        cart_item = CartItem.query.filter_by(id=item_id, user_id=current_user.id).first()
        if not cart_item:
            return jsonify({'message': '购物车商品不存在！'}), 404
        
        book = Book.query.get(cart_item.book_id)
        if book and restore_stock:
            # 只有在需要恢复库存时才恢复
            book.stock += cart_item.quantity
        
        db.session.delete(cart_item)
        db.session.commit()
        
        message = '商品已从购物车中移除！'
        if restore_stock:
            message += '库存已恢复。'
        
        return jsonify({
            'message': message,
            'remaining_stock': book.stock if book else 0
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'删除失败：{str(e)}'}), 500

# 清空购物车
@cart_bp.route('/api/cart/clear', methods=['DELETE'])
@token_required
def clear_cart(current_user):
    try:
        cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
        
        # 恢复所有商品的库存
        for item in cart_items:
            book = Book.query.get(item.book_id)
            if book:
                book.stock += item.quantity
        
        # 删除所有购物车项目
        CartItem.query.filter_by(user_id=current_user.id).delete()
        
        db.session.commit()
        
        return jsonify({'message': '购物车已清空！'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'清空失败：{str(e)}'}), 500