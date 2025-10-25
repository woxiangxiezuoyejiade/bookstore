from flask import Blueprint, request, jsonify
from sqlalchemy.exc import IntegrityError
from sqlalchemy import func, desc
from datetime import datetime, timezone, timedelta
from collections import defaultdict
from models import db, ViewingHistory, Book, User
from .books import book_to_dict
from .auth import token_required

viewing_history_bp = Blueprint('viewing_history', __name__)

@viewing_history_bp.route('/api/viewing-history', methods=['POST'])
@token_required
def add_viewing_history(current_user):
    """添加或更新浏览历史"""
    try:
        current_user_id = current_user.id
        data = request.get_json()
        
        if not data or 'book_id' not in data:
            return jsonify({'error': '缺少book_id参数'}), 400
        
        book_id = data['book_id']
        
        # 检查书籍是否存在
        book = Book.query.get(book_id)
        if not book:
            return jsonify({'error': '书籍不存在'}), 404
        
        # 查找是否已存在该用户对该书籍的浏览记录
        existing_history = ViewingHistory.query.filter_by(
            user_id=current_user_id,
            book_id=book_id
        ).first()
        
        if existing_history:
            # 更新浏览时间
            existing_history.viewed_at = datetime.now(timezone.utc)
            db.session.commit()
            return jsonify({'message': '浏览历史已更新', 'id': existing_history.id}), 200
        else:
            # 创建新的浏览记录
            new_history = ViewingHistory(
                user_id=current_user_id,
                book_id=book_id,
                viewed_at=datetime.now(timezone.utc)
            )
            db.session.add(new_history)
            db.session.commit()
            return jsonify({'message': '浏览历史已创建', 'id': new_history.id}), 201
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'服务器错误: {str(e)}'}), 500

@viewing_history_bp.route('/api/viewing-history/stats/category', methods=['GET'])
@token_required
def get_category_stats(current_user):
    """获取用户浏览历史的图书分类统计"""
    try:
        current_user_id = current_user.id
        print(1234)
        print(current_user_id)
        
        # 查询用户浏览历史中各分类的数量
        category_stats = db.session.query(
            func.coalesce(Book.category, '未分类').label('category'),
            func.count(ViewingHistory.id).label('count')
        ).join(
            ViewingHistory, Book.id == ViewingHistory.book_id
        ).filter(
            ViewingHistory.user_id == current_user_id
        ).group_by(
            func.coalesce(Book.category, '未分类')
        ).all()

        print(category_stats)
        
        # 构建返回数据
        stats_data = []
        for category, count in category_stats:
            # 如果category是枚举类型，转换为字符串值
            category_name = category.value if hasattr(category, 'value') else str(category)
            stats_data.append({
                'category': category_name,
                'count': count
            })
        print(stats_data)
        
        return jsonify({
            'category_stats': stats_data
        }), 200
        
    except Exception as e:
        print(f"分类统计错误: {str(e)}")
        return jsonify({'error': f'服务器错误: {str(e)}'}), 500

@viewing_history_bp.route('/api/viewing-history/stats/daily', methods=['GET'])
@token_required
def get_daily_stats(current_user):
    """获取用户最近7天的每日浏览量统计"""
    try:
        current_user_id = current_user.id
        
        # 获取最近7天的日期范围（使用本地时间）
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=6)
        
        print(f"查询日期范围: {start_date} 到 {end_date}")
        
        # 查询最近7天的浏览记录，使用DATE函数确保正确的日期比较
        daily_stats = db.session.query(
            func.date(ViewingHistory.viewed_at).label('date'),
            func.count(ViewingHistory.id).label('count')
        ).filter(
            ViewingHistory.user_id == current_user_id,
            func.date(ViewingHistory.viewed_at) >= start_date,
            func.date(ViewingHistory.viewed_at) <= end_date
        ).group_by(
            func.date(ViewingHistory.viewed_at)
        ).order_by(
            func.date(ViewingHistory.viewed_at)
        ).all()
        
        print(f"查询到的每日统计: {[(stat.date, stat.count) for stat in daily_stats]}")
        
        # 创建完整的7天数据（包括没有浏览记录的日期）
        # 使用字符串作为键来避免类型问题
        stats_dict = {str(stat.date): stat.count for stat in daily_stats}
        print(f"stats_dict内容: {stats_dict}")
        
        stats_data = []
        
        for i in range(7):
            date = start_date + timedelta(days=i)
            date_str = str(date)
            print(f"循环中的date: {date}, 字符串: {date_str}")
            count = stats_dict.get(date_str, 0)
            print(f"从stats_dict获取到的count: {count}")
            stats_data.append({
                'date': date.isoformat(),
                'count': count
            })
            print(f"日期 {date}: 浏览量 {count}")
        
        return jsonify({
            'daily_stats': stats_data
        }), 200
        
    except Exception as e:
        print(f"每日统计错误: {str(e)}")
        return jsonify({'error': f'服务器错误: {str(e)}'}), 500

@viewing_history_bp.route('/api/viewing-history/stats/time-distribution', methods=['GET'])
@token_required
def get_time_distribution_stats(current_user):
    """获取用户浏览时间分布统计（按小时）"""
    try:
        current_user_id = current_user.id
        
        # 查询浏览记录的小时分布
        time_stats = db.session.query(
            func.extract('hour', ViewingHistory.viewed_at).label('hour'),
            func.count(ViewingHistory.id).label('count')
        ).filter(
            ViewingHistory.user_id == current_user_id
        ).group_by(
            func.extract('hour', ViewingHistory.viewed_at)
        ).all()
        
        # 创建24小时的完整数据
        stats_dict = {int(stat.hour): stat.count for stat in time_stats}
        stats_data = []
        
        for hour in range(24):
            count = stats_dict.get(hour, 0)
            stats_data.append({
                'hour': hour,
                'count': count,
                'time_range': f'{hour:02d}:00-{hour:02d}:59'
            })
        
        return jsonify({
            'time_distribution': stats_data
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'服务器错误: {str(e)}'}), 500

@viewing_history_bp.route('/api/viewing-history/stats/popular-books', methods=['GET'])
@token_required
def get_popular_books_stats(current_user):
    """获取全站浏览次数最多的图书排行"""
    try:
        # 获取限制数量参数
        limit = request.args.get('limit', 10, type=int)
        
        # 查询全站浏览次数最多的图书（不限制用户）
        popular_books = db.session.query(
            Book,
            func.count(ViewingHistory.id).label('view_count')
        ).join(
            ViewingHistory, Book.id == ViewingHistory.book_id
        ).group_by(
            Book.id
        ).order_by(
            desc('view_count')
        ).limit(limit).all()
        
        # 构建返回数据
        stats_data = []
        for book, view_count in popular_books:
            book_data = book_to_dict(book)
            stats_data.append({
                'book': book_data,
                'view_count': view_count
            })
        
        return jsonify({
            'popular_books': stats_data
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'服务器错误: {str(e)}'}), 500

@viewing_history_bp.route('/api/viewing-history', methods=['GET'])
@token_required
def get_viewing_history(current_user):
    """获取用户浏览历史列表"""
    try:
        current_user_id = current_user.id
        print(current_user_id)
        
        # 获取分页参数
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        # 查询浏览历史，按浏览时间倒序排列
        history_query = ViewingHistory.query.filter_by(user_id=current_user_id)\
            .order_by(ViewingHistory.viewed_at.desc())
        print(history_query.all())
        
        # 分页
        paginated_history = history_query.paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        # 构建返回数据
        history_list = []
        for history in paginated_history.items:
            book_data = book_to_dict(history.book)
            history_data = {
                'id': history.id,
                'book': book_data,
                'viewed_at': history.viewed_at.isoformat() if history.viewed_at else None
            }
            history_list.append(history_data)

        print(history_list)
        
        return jsonify({
            'viewing_history': history_list,
            'pagination': {
                'page': paginated_history.page,
                'pages': paginated_history.pages,
                'per_page': paginated_history.per_page,
                'total': paginated_history.total,
                'has_next': paginated_history.has_next,
                'has_prev': paginated_history.has_prev
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'服务器错误: {str(e)}'}), 500

@viewing_history_bp.route('/api/viewing-history/<int:history_id>', methods=['DELETE'])
@token_required
def delete_viewing_history(current_user, history_id):
    """删除指定的浏览历史记录"""
    try:
        current_user_id = current_user.id
        
        # 查找浏览历史记录
        history = ViewingHistory.query.filter_by(
            id=history_id,
            user_id=current_user_id
        ).first()
        
        if not history:
            return jsonify({'error': '浏览历史记录不存在'}), 404
        
        db.session.delete(history)
        db.session.commit()
        
        return jsonify({'message': '浏览历史记录已删除'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'服务器错误: {str(e)}'}), 500

@viewing_history_bp.route('/api/viewing-history/clear', methods=['DELETE'])
@token_required
def clear_viewing_history(current_user):
    """清空用户浏览历史"""
    try:
        current_user_id = current_user.id
        
        # 删除用户的所有浏览历史
        ViewingHistory.query.filter_by(user_id=current_user_id).delete()
        db.session.commit()
        
        return jsonify({'message': '浏览历史已清空'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'服务器错误: {str(e)}'}), 500