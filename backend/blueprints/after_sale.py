from flask import Blueprint, request, jsonify
from models import db, Order, AfterSale, User
from .auth import token_required, admin_required
from datetime import datetime

after_sale_bp = Blueprint('after_sale', __name__)

# 用户申请售后
@after_sale_bp.route('/api/after-sale/apply', methods=['POST'])
@token_required
def apply_after_sale(current_user):
    try:
        data = request.get_json()
        order_id = data.get('order_id')
        after_sale_type = data.get('type')  # 'refund', 'exchange', 'refund_only'
        reason = data.get('reason')
        
        # 修复验证逻辑：使用 is None 而不是 not
        if order_id is None or not after_sale_type or not reason:
            return jsonify({'message': '请提供完整的售后信息'}), 400
        
        # 验证订单
        order = Order.query.filter_by(id=order_id, user_id=current_user.id).first()
        if not order:
            return jsonify({'message': '订单不存在'}), 404
            
        # 检查订单状态是否可以申请售后
        if order.status not in ['completed']:
            return jsonify({'message': '只有已完成的订单才能申请售后'}), 400
            
        # 检查是否已有售后申请
        existing = AfterSale.query.filter_by(order_id=order_id, status='pending').first()
        if existing:
            return jsonify({'message': '该订单已有待处理的售后申请'}), 400
        
        # 创建售后申请
        after_sale = AfterSale(
            order_id=order_id,
            user_id=current_user.id,
            type=after_sale_type,
            reason=reason,
            refund_amount=order.total_amount if after_sale_type in ['refund', 'refund_only'] else None
        )
        
        db.session.add(after_sale)
        db.session.commit()
        
        return jsonify({
            'message': '售后申请提交成功，请等待审核',
            'after_sale_id': after_sale.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'申请失败：{str(e)}'}), 500

# 获取用户的售后申请列表
@after_sale_bp.route('/api/after-sale/my', methods=['GET'])
@token_required
def get_my_after_sales(current_user):
    try:
        after_sales = AfterSale.query.filter_by(user_id=current_user.id).order_by(AfterSale.created_at.desc()).all()
        result = []
        
        for item in after_sales:
            result.append({
                'id': item.id,
                'order_id': item.order_id,
                'order_number': item.order.order_number,
                'type': item.type,
                'reason': item.reason,
                'status': item.status,
                'refund_amount': float(item.refund_amount) if item.refund_amount else None,
                'admin_note': item.admin_note,
                'created_at': item.created_at.isoformat() if item.created_at else None,
                'updated_at': item.updated_at.isoformat() if item.updated_at else None
            })
            
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'message': f'获取失败：{str(e)}'}), 500

# 管理员获取所有售后申请
@after_sale_bp.route('/api/admin/after-sale', methods=['GET'])
@admin_required
def get_all_after_sales(current_user):
    try:
        status = request.args.get('status', '')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        
        query = AfterSale.query
        if status:
            query = query.filter_by(status=status)
            
        pagination = query.order_by(AfterSale.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        result = []
        for item in pagination.items:
            result.append({
                'id': item.id,
                'order_id': item.order_id,
                'order_number': item.order.order_number,
                'user_name': item.user.username,
                'type': item.type,
                'reason': item.reason,
                'status': item.status,
                'refund_amount': float(item.refund_amount) if item.refund_amount else None,
                'admin_note': item.admin_note,
                'created_at': item.created_at.isoformat() if item.created_at else None,
                'updated_at': item.updated_at.isoformat() if item.updated_at else None
            })
            
        return jsonify({
            'after_sales': result,
            'pagination': {
                'page': page,
                'pages': pagination.pages,
                'per_page': per_page,
                'total': pagination.total
            }
        }), 200
        
    except Exception as e:
        return jsonify({'message': f'获取失败：{str(e)}'}), 500

# 管理员处理售后申请
@after_sale_bp.route('/api/admin/after-sale/<int:after_sale_id>/process', methods=['POST'])
@admin_required
def process_after_sale(current_user, after_sale_id):
    try:
        data = request.get_json()
        action = data.get('action')  # 'approve', 'reject'
        admin_note = data.get('admin_note', '')
        
        after_sale = AfterSale.query.get(after_sale_id)
        if not after_sale:
            return jsonify({'message': '售后申请不存在'}), 404
            
        if after_sale.status != 'pending':
            return jsonify({'message': '该售后申请已处理'}), 400
        
        if action == 'approve':
            after_sale.status = 'approved'
            # 如果是退款，更新订单状态
            if after_sale.type in ['refund', 'refund_only']:
                after_sale.order.status = 'refunding'
        elif action == 'reject':
            after_sale.status = 'rejected'
        else:
            return jsonify({'message': '无效的操作'}), 400
            
        after_sale.admin_note = admin_note
        after_sale.update_time = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': f'售后申请已{"通过" if action == "approve" else "拒绝"}',
            'status': after_sale.status
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'处理失败：{str(e)}'}), 500

# 管理员完成售后处理
@after_sale_bp.route('/api/admin/after-sale/<int:after_sale_id>/complete', methods=['POST'])
@admin_required
def complete_after_sale(current_user, after_sale_id):
    try:
        after_sale = AfterSale.query.get(after_sale_id)
        if not after_sale:
            return jsonify({'message': '售后申请不存在'}), 404
            
        if after_sale.status != 'approved':
            return jsonify({'message': '只能完成已通过的售后申请'}), 400
        
        after_sale.status = 'completed'
        after_sale.update_time = datetime.utcnow()
        
        # 更新订单状态
        if after_sale.type in ['refund', 'refund_only']:
            after_sale.order.status = 'refunded'
        
        db.session.commit()
        
        return jsonify({
            'message': '售后处理完成',
            'status': after_sale.status
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'完成失败：{str(e)}'}), 500

# 获取售后申请详情
@after_sale_bp.route('/api/after-sale/<int:after_sale_id>', methods=['GET'])
@token_required
def get_after_sale_detail(current_user, after_sale_id):
    try:
        after_sale = AfterSale.query.get(after_sale_id)
        if not after_sale:
            return jsonify({'message': '售后申请不存在'}), 404
            
        # 检查权限
        if after_sale.user_id != current_user.id and not current_user.admin:
            return jsonify({'message': '无权访问'}), 403
            
        result = {
            'id': after_sale.id,
            'order_id': after_sale.order_id,
            'order_number': after_sale.order.order_number,
            'type': after_sale.type,
            'reason': after_sale.reason,
            'status': after_sale.status,
            'refund_amount': float(after_sale.refund_amount) if after_sale.refund_amount else None,
            'admin_note': after_sale.admin_note,
            'created_at': after_sale.created_at.isoformat() if after_sale.created_at else None,
            'updated_at': after_sale.updated_at.isoformat() if after_sale.updated_at else None,
            'order': {
                'id': after_sale.order.id,
                'order_number': after_sale.order.order_number,
                'total_amount': float(after_sale.order.total_amount),
                'status': after_sale.order.status
            }
        }
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'message': f'获取失败：{str(e)}'}), 500