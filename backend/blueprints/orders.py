from flask import Blueprint, request, jsonify
from models import db, Order, OrderItem, Book, Address, User
from datetime import datetime
import uuid
from .auth import token_required

orders_bp = Blueprint('orders', __name__)

@orders_bp.route('/api/orders/preview', methods=['POST'])
@token_required
def create_order_preview(current_user):
    """创建订单预览（不实际创建订单）"""
    try:
        user_id = current_user.id
        data = request.get_json()
        
        items = data.get('items', [])
        address_id = data.get('address_id')
        
        if not items:
            return jsonify({'message': '订单项不能为空'}), 400
            
        if not address_id:
            return jsonify({'message': '收货地址不能为空'}), 400
        
        # 验证地址是否属于当前用户
        address = Address.query.filter_by(id=address_id, user_id=user_id).first()
        if not address:
            return jsonify({'message': '收货地址不存在'}), 404
        
        total_amount = 0
        preview_items = []
        
        for item in items:
            book_id = item.get('book_id')
            quantity = item.get('quantity', 1)
            
            book = Book.query.get(book_id)
            if not book:
                return jsonify({'message': f'图书 {book_id} 不存在'}), 404
                
            if book.stock < quantity:
                return jsonify({'message': f'图书 {book.title} 库存不足'}), 400
            
            # 计算价格（优先使用促销价格）
            price = book.promotion_price if book.promotion_price else book.price
            item_total = price * quantity
            total_amount += item_total
            
            preview_items.append({
                'book_id': book.id,
                'book_title': book.title,
                'book_author': book.author,
                'book_image': book.image_url,
                'price': float(price),
                'quantity': quantity,
                'subtotal': float(item_total)
            })
        
        preview_data = {
            'items': preview_items,
            'address': {
                'id': address.id,
                'recipient_name': address.recipient_name,
                'phone': address.phone,
                'full_address': f"{address.province} {address.city} {address.district} {address.detailed_address}",
                'postal_code': address.postal_code
            },
            'total_amount': float(total_amount),
            'shipping_fee': 0.0,  # 免运费
            'final_amount': float(total_amount)
        }
        
        return jsonify(preview_data), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@orders_bp.route('/api/orders', methods=['POST'])
@token_required
def create_order(current_user):
    """创建订单"""
    try:
        user_id = current_user.id
        data = request.get_json()
        
        items = data.get('items', [])
        address_id = data.get('address_id')
        total_amount = data.get('total_amount', 0)
        
        if not items:
            return jsonify({'message': '订单项不能为空'}), 400
            
        if not address_id:
            return jsonify({'message': '收货地址不能为空'}), 400
        
        # 验证地址是否属于当前用户
        address = Address.query.filter_by(id=address_id, user_id=user_id).first()
        if not address:
            return jsonify({'message': '收货地址不存在'}), 404
        
        # 创建订单
        order = Order(
            user_id=user_id,
            address_id=address_id,
            total_amount=total_amount,
            status='pending'
        )
        
        db.session.add(order)
        
        # 创建订单项并检查库存
        for item in items:
            book_id = item.get('book_id')
            quantity = item.get('quantity', 1)
            price = item.get('price')
            
            book = Book.query.get(book_id)
            if not book:
                db.session.rollback()
                return jsonify({'message': f'图书 {book_id} 不存在'}), 404
                
            if book.stock < quantity:
                db.session.rollback()
                return jsonify({'message': f'图书 {book.title} 库存不足'}), 400
            
            # 减少库存
            book.stock -= quantity
            
            # 创建订单项
            order_item = OrderItem(
                order_id=order.id,
                book_id=book_id,
                quantity=quantity,
                price=price
            )
            
            db.session.add(order_item)
        
        db.session.commit()
        
        return jsonify({
            'message': '订单创建成功',
            'order': {
                'id': order.id,
                'order_number': str(order.id).zfill(8),  # 使用 id 生成订单号
                'total_amount': float(order.total_amount),
                'status': order.status,
                'created_at': order.created_at.isoformat(),
                'updated_at': order.updated_at.isoformat()
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 500

@orders_bp.route('/api/orders', methods=['GET'])
@token_required
def get_orders(current_user):
    """获取用户订单列表"""
    try:
        user_id = current_user.id
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        status = request.args.get('status')
        
        query = Order.query.filter_by(user_id=user_id)
        
        if status:
            query = query.filter_by(status=status)
        
        orders = query.order_by(Order.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        orders_data = []
        for order in orders.items:
            order_items = OrderItem.query.filter_by(order_id=order.id).all()
            items_data = []
            
            for item in order_items:
                book = Book.query.get(item.book_id)
                items_data.append({
                    'id': item.id,
                    'book_id': item.book_id,
                    'book': {
                        'id': book.id if book else None,
                        'title': book.title if book else '未知图书',
                        'author': book.author if book else '未知作者',
                        'image_url': book.image_url if book else None
                    } if book else None,
                    'quantity': item.quantity,
                    'price': float(item.price),
                    'subtotal': float(item.price * item.quantity)
                })
            
            address = Address.query.get(order.address_id)
            
            orders_data.append({
                'id': order.id,
                'order_number': str(order.id).zfill(8),  # 使用 id 生成订单号
                'total_amount': float(order.total_amount),
                'status': order.status,
                'created_at': order.created_at.isoformat(),
                'updated_at': order.updated_at.isoformat(),
                'items': items_data,
                'address': {
                    'id': address.id,
                    'recipient_name': address.recipient_name,
                    'phone': address.phone,
                    'province': address.province,
                    'city': address.city,
                    'district': address.district,
                    'detailed_address': address.detailed_address,
                    'postal_code': address.postal_code,
                    'full_address': f"{address.province} {address.city} {address.district} {address.detailed_address}"
                } if address else None
            })
        
        return jsonify({
            'orders': orders_data,
            'total': orders.total,
            'pagination': {
                'page': orders.page,
                'pages': orders.pages,
                'per_page': orders.per_page,
                'total': orders.total
            }
        }), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@orders_bp.route('/api/orders/<order_id>', methods=['GET'])
@token_required
def get_order_detail(current_user, order_id):
    """获取订单详情"""
    try:
        user_id = current_user.id
        
        order = Order.query.filter_by(id=order_id, user_id=user_id).first()
        if not order:
            return jsonify({'message': '订单不存在'}), 404
        
        order_items = OrderItem.query.filter_by(order_id=order.id).all()
        items_data = []
        
        for item in order_items:
            book = Book.query.get(item.book_id)
            items_data.append({
                'id': item.id,
                'book_id': item.book_id,
                'book': {
                    'id': book.id if book else None,
                    'title': book.title if book else '未知图书',
                    'author': book.author if book else '未知作者',
                    'image_url': book.image_url if book else None
                } if book else None,
                'quantity': item.quantity,
                'price': float(item.price),
                'subtotal': float(item.price * item.quantity)
            })
        
        address = Address.query.get(order.address_id)
        
        order_data = {
            'id': order.id,
            'order_number': str(order.id).zfill(8),  # 使用 id 生成订单号
            'total_amount': float(order.total_amount),
            'status': order.status,
            'created_at': order.created_at.isoformat(),
            'updated_at': order.updated_at.isoformat(),
            'items': items_data,
            'address': {
                'id': address.id,
                'recipient_name': address.recipient_name,
                'phone': address.phone,
                'province': address.province,
                'city': address.city,
                'district': address.district,
                'detailed_address': address.detailed_address,
                'postal_code': address.postal_code,
                'full_address': f"{address.province} {address.city} {address.district} {address.detailed_address}"
            } if address else None
        }
        
        return jsonify(order_data), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@orders_bp.route('/api/orders/<order_id>/cancel', methods=['POST'])
@token_required
def cancel_order(current_user, order_id):
    """取消订单"""
    try:
        user_id = current_user.id
        
        order = Order.query.filter_by(id=order_id, user_id=user_id).first()
        if not order:
            return jsonify({'message': '订单不存在'}), 404
        
        if order.status != 'pending':
            return jsonify({'message': '只能取消待处理的订单'}), 400
        
        # 恢复库存
        order_items = OrderItem.query.filter_by(order_id=order.id).all()
        for item in order_items:
            book = Book.query.get(item.book_id)
            if book:
                book.stock += item.quantity
        
        order.status = 'cancelled'
        order.updated_at = datetime.now()
        db.session.commit()
        
        return jsonify({'message': '订单已取消'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 500

@orders_bp.route('/api/orders/<order_id>/pay', methods=['POST'])
@token_required
def pay_order(current_user, order_id):
    """支付订单"""
    try:
        user_id = current_user.id
        
        order = Order.query.filter_by(id=order_id, user_id=user_id).first()
        if not order:
            return jsonify({'message': '订单不存在'}), 404
        
        if order.status != 'pending':
            return jsonify({'message': '订单状态不正确，无法支付'}), 400
        
        # 模拟支付成功
        order.status = 'paid'
        order.updated_at = datetime.now()
        db.session.commit()
        
        return jsonify({'message': '支付成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 500

@orders_bp.route('/api/orders/<order_id>/confirm', methods=['POST'])
@token_required
def confirm_order(current_user, order_id):
    """确认收货"""
    try:
        user_id = current_user.id
        
        order = Order.query.filter_by(id=order_id, user_id=user_id).first()
        if not order:
            return jsonify({'message': '订单不存在'}), 404
        
        if order.status != 'shipped':
            return jsonify({'message': '订单状态不正确，无法确认收货'}), 400
        
        order.status = 'completed'
        order.updated_at = datetime.now()
        db.session.commit()
        
        return jsonify({'message': '确认收货成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 500

@orders_bp.route('/api/orders/<order_id>/buy-again', methods=['POST'])
@token_required
def buy_again(current_user, order_id):
    """再次购买"""
    try:
        from .cart import CartItem
        user_id = current_user.id
        
        order = Order.query.filter_by(id=order_id, user_id=user_id).first()
        if not order:
            return jsonify({'message': '订单不存在'}), 404
        
        # 获取订单商品
        order_items = OrderItem.query.filter_by(order_id=order.id).all()
        
        # 用于记录添加失败的商品
        failed_items = []
        success_count = 0
        
        for item in order_items:
            # 检查商品是否还存在
            book = Book.query.get(item.book_id)
            if not book:
                failed_items.append(f'{item.book_id}（商品已下架）')
                continue
            
            # 检查库存是否充足
            if book.stock < item.quantity:
                failed_items.append(f'{book.title}（库存不足，当前库存：{book.stock}）')
                continue
                
            # 检查购物车中是否已有该商品
            existing_cart_item = CartItem.query.filter_by(
                user_id=user_id, 
                book_id=item.book_id
            ).first()
            
            if existing_cart_item:
                # 检查购物车中现有数量加上要添加的数量是否超过库存
                total_quantity = existing_cart_item.quantity + item.quantity
                if total_quantity > book.stock:
                    available_quantity = book.stock - existing_cart_item.quantity
                    if available_quantity > 0:
                        existing_cart_item.quantity = book.stock
                        failed_items.append(f'{book.title}（部分添加，库存不足）')
                    else:
                        failed_items.append(f'{book.title}（购物车中已有足够数量）')
                        continue
                else:
                    # 更新数量
                    existing_cart_item.quantity += item.quantity
            else:
                # 添加新的购物车项
                cart_item = CartItem(
                    user_id=user_id,
                    book_id=item.book_id,
                    quantity=item.quantity
                )
                db.session.add(cart_item)
            
            success_count += 1
        
        db.session.commit()
        
        # 构建返回消息
        if success_count > 0 and not failed_items:
            return jsonify({'message': '所有商品已添加到购物车'}), 200
        elif success_count > 0 and failed_items:
            message = f'部分商品已添加到购物车。以下商品添加失败：{"、".join(failed_items)}'
            return jsonify({'message': message}), 200
        else:
            message = f'无法添加任何商品到购物车：{"、".join(failed_items)}'
            return jsonify({'message': message}), 400
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 500

@orders_bp.route('/api/orders/<order_id>/update-address', methods=['PUT'])
@token_required
def update_order_address(current_user, order_id):
    """修改订单地址（仅限已付款但未发货的订单）"""
    try:
        user_id = current_user.id
        data = request.get_json()
        address_id = data.get('address_id')
        
        if not address_id:
            return jsonify({'message': '收货地址不能为空'}), 400
        
        # 验证订单
        order = Order.query.filter_by(id=order_id, user_id=user_id).first()
        if not order:
            return jsonify({'message': '订单不存在'}), 404
        
        # 只有已付款但未发货的订单才能修改地址
        if order.status not in ['paid']:
            return jsonify({'message': '只有已付款但未发货的订单才能修改地址'}), 400
        
        # 验证地址是否属于当前用户
        address = Address.query.filter_by(id=address_id, user_id=user_id).first()
        if not address:
            return jsonify({'message': '收货地址不存在'}), 404
        
        # 更新订单地址
        order.address_id = address_id
        order.updated_at = datetime.now()
        db.session.commit()
        
        return jsonify({
            'message': '地址修改成功',
            'address': {
                'id': address.id,
                'recipient_name': address.recipient_name,
                'phone': address.phone,
                'full_address': f"{address.province} {address.city} {address.district} {address.detailed_address}",
                'postal_code': address.postal_code
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 500

# 管理员订单API接口
@orders_bp.route('/api/admin/orders', methods=['GET'])
@token_required
def get_admin_orders(current_user):
    """管理员获取所有订单"""
    try:
        # 检查是否为管理员
        if not current_user.admin:
            return jsonify({'message': '权限不足'}), 403
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        status = request.args.get('status')
        
        query = Order.query
        
        if status:
            query = query.filter_by(status=status)
        
        orders = query.order_by(Order.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        orders_data = []
        for order in orders.items:
            user = User.query.get(order.user_id)
            order_items = OrderItem.query.filter_by(order_id=order.id).all()
            items_data = []
            
            for item in order_items:
                book = Book.query.get(item.book_id)
                items_data.append({
                    'id': item.id,
                    'book_id': item.book_id,
                    'book': {
                        'id': book.id if book else None,
                        'title': book.title if book else '未知图书',
                        'author': book.author if book else '未知作者',
                        'image_url': book.image_url if book else None
                    } if book else None,
                    'quantity': item.quantity,
                    'price': float(item.price),
                    'subtotal': float(item.price * item.quantity)
                })
            
            address = Address.query.get(order.address_id)
            
            orders_data.append({
                'id': order.id,
                'order_number': str(order.id).zfill(8),
                'user': {
                    'id': user.id if user else None,
                    'username': user.username if user else '未知用户'
                } if user else None,
                'total_amount': float(order.total_amount),
                'status': order.status,
                'created_at': order.created_at.isoformat(),
                'updated_at': order.updated_at.isoformat(),
                'items': items_data,
                'address': {
                    'id': address.id,
                    'recipient_name': address.recipient_name,
                    'phone': address.phone,
                    'province': address.province,
                    'city': address.city,
                    'district': address.district,
                    'detailed_address': address.detailed_address,
                    'postal_code': address.postal_code,
                    'full_address': f"{address.province} {address.city} {address.district} {address.detailed_address}"
                } if address else None
            })
        
        return jsonify({
            'orders': orders_data,
            'total': orders.total,
            'pagination': {
                'page': orders.page,
                'pages': orders.pages,
                'per_page': orders.per_page,
                'total': orders.total
            }
        }), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@orders_bp.route('/api/admin/orders/<order_id>/ship', methods=['POST'])
@token_required
def ship_order(current_user, order_id):
    """管理员发货"""
    try:
        # 检查是否为管理员
        if not current_user.admin:
            return jsonify({'message': '权限不足'}), 403
        
        order = Order.query.get(order_id)
        if not order:
            return jsonify({'message': '订单不存在'}), 404
        
        if order.status != 'paid':
            return jsonify({'message': '订单状态不正确，无法发货'}), 400
        
        order.status = 'shipped'
        order.updated_at = datetime.now()
        db.session.commit()
        
        return jsonify({'message': '发货成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 500

# 新增：管理员获取单个订单详情
@orders_bp.route('/api/admin/orders/<order_id>', methods=['GET'])
@token_required
def get_admin_order_detail(current_user, order_id):
    """管理员获取订单详情"""
    try:
        # 检查是否为管理员
        if not current_user.admin:
            return jsonify({'message': '权限不足'}), 403
        
        order = Order.query.get(order_id)
        if not order:
            return jsonify({'message': '订单不存在'}), 404
        
        user = User.query.get(order.user_id)
        order_items = OrderItem.query.filter_by(order_id=order.id).all()
        items_data = []
        
        for item in order_items:
            book = Book.query.get(item.book_id)
            items_data.append({
                'id': item.id,
                'book_id': item.book_id,
                'book': {
                    'id': book.id if book else None,
                    'title': book.title if book else '未知图书',
                    'author': book.author if book else '未知作者',
                    'image_url': book.image_url if book else None
                } if book else None,
                'quantity': item.quantity,
                'price': float(item.price),
                'subtotal': float(item.price * item.quantity)
            })
        
        address = Address.query.get(order.address_id)
        
        order_data = {
            'id': order.id,
            'order_number': str(order.id).zfill(8),
            'user': {
                'id': user.id if user else None,
                'username': user.username if user else '未知用户',
                'email': user.email if user else None
            } if user else None,
            'total_amount': float(order.total_amount),
            'status': order.status,
            'created_at': order.created_at.isoformat(),
            'updated_at': order.updated_at.isoformat(),
            'items': items_data,
            'address': {
                'id': address.id,
                'recipient_name': address.recipient_name,
                'phone': address.phone,
                'province': address.province,
                'city': address.city,
                'district': address.district,
                'detailed_address': address.detailed_address,
                'postal_code': address.postal_code,
                'full_address': f"{address.province} {address.city} {address.district} {address.detailed_address}"
            } if address else None
        }
        
        return jsonify(order_data), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500
    
@orders_bp.route('/api/orders/<order_id>', methods=['DELETE'])
@token_required
def delete_order(current_user, order_id):
    """删除订单（仅限已完成或已取消的订单）"""
    try:
        user_id = current_user.id

        # 查询订单
        order = Order.query.filter_by(id=order_id, user_id=user_id).first()
        if not order:
            return jsonify({'message': '订单不存在'}), 404

        # 只能删除已完成或已取消的订单
        if order.status not in ['completed', 'cancelled']:
            return jsonify({'message': '只能删除已完成或已取消的订单'}), 400

        # 删除订单项
        OrderItem.query.filter_by(order_id=order.id).delete()

        # 删除订单
        db.session.delete(order)
        db.session.commit()

        return jsonify({'message': '订单已删除'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 500