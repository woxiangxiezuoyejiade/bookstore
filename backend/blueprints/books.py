from flask import Blueprint, jsonify, request, current_app, send_file, make_response
from models import db, Book, BookCategory, BookImage, ViewingHistory
from sqlalchemy import or_, and_
from datetime import datetime, timezone
from werkzeug.utils import secure_filename
import os
import uuid
import json  # 添加这个导入
import jwt
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
import tempfile

# 创建蓝图
books_bp = Blueprint('books', __name__)

# 允许的文件扩展名
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def ensure_upload_folder():
    """确保上传文件夹存在"""
    upload_folder = current_app.config['UPLOAD_FOLDER']
    if not os.path.exists(upload_folder):
        os.makedirs(upload_folder)
    return upload_folder

# 辅助函数：将图书对象转换为字典
def book_to_dict(book):
    # 获取第一张图片作为封面
    first_image = BookImage.query.filter_by(book_id=book.id).order_by(BookImage.sort_order.asc()).first()
    image_url = first_image.image_url if first_image else None
    
    # 获取所有图片
    all_images_query = BookImage.query.filter_by(book_id=book.id).order_by(BookImage.sort_order.asc()).all()
    all_images = [{
        'id': img.image_id, 
        'url': img.image_url, 
        'sort_order': img.sort_order
    } for img in all_images_query]
    
    return {
        'id': book.id,
        'title': book.title,
        'author': book.author,
        'description': book.description,
        'price': book.price,
        'stock': book.stock,
        'category': book.category.value if book.category else None,
        'category_key': book.category.name if book.category else None,
        'image_url': image_url,  # 确保返回正确的图片URL
        'images': all_images,    # 确保返回正确的图片列表
        'create_time': book.create_time.isoformat() if book.create_time else None,
        'promotion_price': book.promotion_price,
        'current_promotion': {
            'id': book.current_promotion.promotion.id,
            'name': book.current_promotion.promotion.name,
            'type': book.current_promotion.promotion.type.value,
            'value': book.current_promotion.promotion.value,
            'start_time': book.current_promotion.start_time.isoformat(),
            'end_time': book.current_promotion.end_time.isoformat()
        } if book.current_promotion else None
    }

# 获取所有图书（支持分页、搜索和排序）
@books_bp.route('/api/books', methods=['GET'])
def get_books():
    # 获取查询参数
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    author = request.args.get('author', '')
    on_promotion = request.args.get('on_promotion', False, type=bool)
    promotion_type = request.args.get('promotion_type', '')
    sort_by = request.args.get('sort_by', 'create_time')  # 默认按创建时间排序
    sort_order = request.args.get('sort_order', 'desc')   # 默认降序
    
    # 构建查询
    query = Book.query
    
    # 搜索条件
    if search:
        search_filter = or_(
            Book.title.contains(search),
            Book.author.contains(search),
            Book.description.contains(search)
        )
        query = query.filter(search_filter)
    
    # 按作者筛选
    if author:
        query = query.filter(Book.author.contains(author))
    
    # 按分类筛选
    if category and category.upper() not in ['', 'ALL', '全部分类', 'ALL_CATEGORIES']:
        try:
            category_enum = BookCategory[category.upper()]
            query = query.filter(Book.category == category_enum)
        except KeyError:
            return jsonify({'error': '无效的图书分类'}), 400
    
    # 筛选有促销的书籍
    if on_promotion:
        from models import BookPromotion
        now = datetime.now(timezone.utc)
        query = query.join(BookPromotion).filter(
            BookPromotion.start_time <= now,
            BookPromotion.end_time >= now,
            BookPromotion.is_active == True
        )
    
    # 按促销类型筛选
    if promotion_type:
        from models import BookPromotion, Promotion, PromotionType
        now = datetime.now(timezone.utc)
        try:
            # 将字符串转换为枚举值
            promotion_enum = PromotionType(promotion_type)
            query = query.join(BookPromotion).join(Promotion).filter(
                BookPromotion.start_time <= now,
                BookPromotion.end_time >= now,
                BookPromotion.is_active == True,
                Promotion.type == promotion_enum
            )
        except ValueError:
            # 如果传入的促销类型无效，返回空结果
            query = query.filter(False)
    
    # 排序
    sort_column = None
    if sort_by == 'title':
        sort_column = Book.title
    elif sort_by == 'author':
        sort_column = Book.author
    elif sort_by == 'price':
        sort_column = Book.price
    elif sort_by == 'stock':
        sort_column = Book.stock
    elif sort_by == 'category':
        sort_column = Book.category
    elif sort_by == 'create_time':
        sort_column = Book.create_time
    else:
        sort_column = Book.create_time  # 默认排序字段
    
    if sort_order.lower() == 'asc':
        query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(sort_column.desc())
    
    # 分页
    pagination = query.paginate(
        page=page, 
        per_page=per_page, 
        error_out=False
    )
    
    books = pagination.items
    result = [book_to_dict(book) for book in books]
    
    return jsonify({
        'books': result,
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total': pagination.total,
            'pages': pagination.pages,
            'has_prev': pagination.has_prev,
            'has_next': pagination.has_next
        }
    }), 200

# 获取单本图书详情
@books_bp.route('/api/books/<int:book_id>', methods=['GET'])
def get_book(book_id):
    book = Book.query.get_or_404(book_id)
    print(book)
    
    # 如果用户已登录，记录浏览历史
    try:
        token = request.headers.get('Authorization')
        current_user_id = None
        
        print(f"Debug: Token received: {token}")
        
        if token and token.startswith('Bearer '):
            token = token[7:]
            try:
                data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
                current_user_id = data.get('user_id')
                print(f"Debug: Decoded user_id: {current_user_id}")
            except (jwt.ExpiredSignatureError, jwt.InvalidTokenError) as e:
                print(f"Debug: JWT decode error: {e}")
                pass
        
        if current_user_id:
            print(f"Debug: Recording history for user {current_user_id}, book {book_id}")
            # 查找是否已存在该用户对该书籍的浏览记录
            existing_history = ViewingHistory.query.filter_by(
                user_id=current_user_id,
                book_id=book_id
            ).first()
            
            if existing_history:
                 # 更新浏览时间
                 existing_history.viewed_at = datetime.now(timezone.utc)
                 print(f"Debug: Updated existing history record {existing_history.id}")
            else:
                  # 创建新的浏览记录
                  new_history = ViewingHistory(
                      user_id=current_user_id,
                      book_id=book_id,
                      viewed_at=datetime.now(timezone.utc)
                  )
                  db.session.add(new_history)
                  print(f"Debug: Created new history record")
            
            db.session.commit()
            print(f"Debug: Database commit successful")
        else:
            print(f"Debug: No current_user_id found")
    except Exception as e:
        # 浏览历史记录失败不应该影响获取书籍信息
        print(f"Debug: Exception in viewing history: {e}")
        db.session.rollback()
        pass
    
    return jsonify(book_to_dict(book)), 200

# 创建新图书
@books_bp.route('/api/books', methods=['POST'])
def create_book():
    try:
        # 检查请求类型
        if request.content_type and 'multipart/form-data' in request.content_type:
            # 处理包含文件的表单数据
            data = request.form.to_dict()
            uploaded_files = request.files.getlist('images')
        else:
            # 处理JSON数据（向下兼容）
            data = request.get_json() or {}
            uploaded_files = []
        
        # 验证必填字段
        required_fields = ['title', 'author', 'price', 'stock']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'error': f'缺少必填字段: {field}'}), 400
        
        # 处理分类
        category = None
        if 'category' in data and data['category']:
            try:
                category = BookCategory[data['category'].upper()]
            except KeyError:
                return jsonify({'error': '无效的图书分类'}), 400
        else:
            category = BookCategory.FICTION  # 默认分类
        
        # 确保上传文件夹存在
        ensure_upload_folder()
        
        # 创建图书记录
        book = Book(
            title=data['title'],
            author=data['author'],
            description=data.get('description', ''),
            price=float(data['price']),
            stock=int(data['stock']),
            category=category
        )
        
        db.session.add(book)
        db.session.flush()  # 获取book.id但不提交事务
        
        # 处理图片文件上传
        saved_files = []  # 记录已保存的文件，用于错误时清理
        
        if uploaded_files:
            for index, file in enumerate(uploaded_files):
                if file and file.filename and allowed_file(file.filename):
                    # 生成安全的文件名
                    filename = secure_filename(file.filename)
                    unique_filename = f"{uuid.uuid4()}_{filename}"
                    file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
                    
                    # 保存文件
                    file.save(file_path)
                    saved_files.append(file_path)
                    
                    # 创建图片记录
                    file_url = f"/static/uploads/{unique_filename}"
                    book_image = BookImage(
                        book_id=book.id,
                        image_url=file_url,
                        sort_order=index
                    )
                    db.session.add(book_image)
        
        # 处理传统的images数组（向下兼容）
        elif 'images' in data and data['images']:
            try:
                images_data = json.loads(data['images']) if isinstance(data['images'], str) else data['images']
                for index, image_url in enumerate(images_data):
                    if image_url:
                        book_image = BookImage(
                            book_id=book.id,
                            image_url=image_url,
                            sort_order=index
                        )
                        db.session.add(book_image)
            except (json.JSONDecodeError, TypeError):
                pass
        
        # 处理单图片URL（向下兼容）
        elif 'image_url' in data and data['image_url']:
            book_image = BookImage(
                book_id=book.id,
                image_url=data['image_url'],
                sort_order=0
            )
            db.session.add(book_image)
        
        # 提交事务
        db.session.commit()
        
        return jsonify({
            'message': '图书创建成功',
            'book': book_to_dict(book)
        }), 201
        
    except ValueError as e:
        db.session.rollback()
        # 清理已保存的文件
        for file_path in saved_files:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except:
                pass
        return jsonify({'error': '数据格式错误'}), 400
    except Exception as e:
        db.session.rollback()
        # 清理已保存的文件
        for file_path in saved_files:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except:
                pass
        return jsonify({'error': f'创建图书失败: {str(e)}'}), 500

# 更新图书信息
@books_bp.route('/api/books/<int:book_id>', methods=['PUT'])
def update_book(book_id):
    book = Book.query.get_or_404(book_id)
    
    try:
        # 检查请求类型
        if request.content_type and 'multipart/form-data' in request.content_type:
            # 处理包含文件的表单数据
            data = request.form.to_dict()
            uploaded_files = request.files.getlist('images')
        else:
            # 处理JSON数据（向下兼容）
            data = request.get_json() or {}
            uploaded_files = []
        
        # 更新基本字段
        if 'title' in data:
            book.title = data['title']
        if 'author' in data:
            book.author = data['author']
        if 'description' in data:
            book.description = data['description']
        if 'price' in data:
            book.price = float(data['price'])
        if 'stock' in data:
            book.stock = int(data['stock'])
        if 'category' in data:
            try:
                book.category = BookCategory[data['category'].upper()]
            except KeyError:
                return jsonify({'error': '无效的图书分类'}), 400
        
        # 处理图片更新 - 始终替换模式
        if uploaded_files or 'images' in data or 'image_url' in data:
            # 获取旧图片文件路径（用于删除）
            old_images = BookImage.query.filter_by(book_id=book.id).all()
            old_file_paths = []
            for old_img in old_images:
                if old_img.image_url.startswith('/static/uploads/'):
                    filename = old_img.image_url.replace('/static/uploads/', '')
                    file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                    if os.path.exists(file_path):
                        old_file_paths.append(file_path)
            
            # 删除旧图片记录
            BookImage.query.filter_by(book_id=book.id).delete()
            
            # 确保上传文件夹存在
            ensure_upload_folder()
            
            saved_files = []  # 记录新保存的文件
            
            # 处理新上传的文件
            if uploaded_files:
                for index, file in enumerate(uploaded_files):
                    if file and file.filename and allowed_file(file.filename):
                        # 生成安全的文件名
                        filename = secure_filename(file.filename)
                        unique_filename = f"{uuid.uuid4()}_{filename}"
                        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
                        
                        # 保存文件
                        file.save(file_path)
                        saved_files.append(file_path)
                        
                        # 创建图片记录
                        file_url = f"/static/uploads/{unique_filename}"
                        book_image = BookImage(
                            book_id=book.id,
                            image_url=file_url,
                            sort_order=index
                        )
                        db.session.add(book_image)
            
            # 处理传统的images数组（向下兼容）
            elif 'images' in data and data['images']:
                try:
                    images_data = json.loads(data['images']) if isinstance(data['images'], str) else data['images']
                    for index, image_url in enumerate(images_data):
                        if image_url:
                            book_image = BookImage(
                                book_id=book.id,
                                image_url=image_url,
                                sort_order=index
                            )
                            db.session.add(book_image)
                except (json.JSONDecodeError, TypeError):
                    pass
            
            # 处理单图片URL（向下兼容）
            elif 'image_url' in data and data['image_url']:
                book_image = BookImage(
                    book_id=book.id,
                    image_url=data['image_url'],
                    sort_order=0
                )
                db.session.add(book_image)
            
            # 提交事务后删除旧文件
            db.session.commit()
            
            # 删除旧的图片文件
            for old_file_path in old_file_paths:
                try:
                    os.remove(old_file_path)
                except:
                    pass  # 忽略删除失败的情况
        else:
            # 没有图片更新，直接提交
            db.session.commit()
        
        return jsonify({
            'message': '图书更新成功',
            'book': book_to_dict(book)
        }), 200
        
    except ValueError as e:
        db.session.rollback()
        # 清理已保存的文件
        if 'saved_files' in locals():
            for file_path in saved_files:
                try:
                    if os.path.exists(file_path):
                        os.remove(file_path)
                except:
                    pass
        return jsonify({'error': '数据格式错误'}), 400
    except Exception as e:
        db.session.rollback()
        # 清理已保存的文件
        if 'saved_files' in locals():
            for file_path in saved_files:
                try:
                    if os.path.exists(file_path):
                        os.remove(file_path)
                except:
                    pass
        return jsonify({'error': f'更新图书失败: {str(e)}'}), 500

# 删除图书
@books_bp.route('/api/books/<int:book_id>', methods=['DELETE'])
def delete_book(book_id):
    book = Book.query.get_or_404(book_id)
    
    try:
        # 获取所有关联的图片记录
        book_images = BookImage.query.filter_by(book_id=book.id).all()
        
        # 收集需要删除的文件路径
        files_to_delete = []
        for book_image in book_images:
            if book_image.image_url.startswith('/static/uploads/'):
                filename = book_image.image_url.replace('/static/uploads/', '')
                file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                if os.path.exists(file_path):
                    files_to_delete.append(file_path)
        
        # 删除相关的图片记录
        BookImage.query.filter_by(book_id=book.id).delete()
        
        # 删除图书
        db.session.delete(book)
        db.session.commit()
        
        # 删除关联的图片文件
        for file_path in files_to_delete:
            try:
                os.remove(file_path)
            except Exception as e:
                # 记录删除失败，但不影响主要操作
                current_app.logger.warning(f'Failed to delete image file {file_path}: {str(e)}')
        
        return jsonify({'message': '图书删除成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '删除图书失败'}), 500

# 批量删除图书
@books_bp.route('/api/books/batch', methods=['DELETE'])
def batch_delete_books():
    data = request.get_json()
    book_ids = data.get('book_ids', [])
    
    if not book_ids:
        return jsonify({'error': '请提供要删除的图书ID列表'}), 400
    
    try:
        # 获取所有关联的图片记录
        book_images = BookImage.query.filter(BookImage.book_id.in_(book_ids)).all()
        
        # 收集需要删除的文件路径
        files_to_delete = []
        for book_image in book_images:
            if book_image.image_url.startswith('/static/uploads/'):
                filename = book_image.image_url.replace('/static/uploads/', '')
                file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                if os.path.exists(file_path):
                    files_to_delete.append(file_path)
        
        # 删除相关的图片记录
        BookImage.query.filter(BookImage.book_id.in_(book_ids)).delete(synchronize_session=False)
        
        # 批量删除图书
        deleted_count = Book.query.filter(Book.id.in_(book_ids)).delete(synchronize_session=False)
        db.session.commit()
        
        # 删除关联的图片文件
        for file_path in files_to_delete:
            try:
                os.remove(file_path)
            except Exception as e:
                # 记录删除失败，但不影响主要操作
                current_app.logger.warning(f'Failed to delete image file {file_path}: {str(e)}')
        
        return jsonify({
            'message': f'成功删除 {deleted_count} 本图书'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '批量删除图书失败'}), 500

# 获取图书分类列表
@books_bp.route('/api/books/categories', methods=['GET'])
def get_categories():
    categories = []
    for category in BookCategory:
        categories.append({
            'key': category.name,
            'value': category.value
        })
    return jsonify(categories), 200

# 按分类统计图书数量
@books_bp.route('/api/books/stats/category', methods=['GET'])
def get_category_stats():
    stats = []
    for category in BookCategory:
        count = Book.query.filter_by(category=category).count()
        stats.append({
            'category': category.value,
            'category_key': category.name,
            'count': count
        })
    return jsonify(stats), 200

# 图片上传接口
@books_bp.route('/api/upload/images', methods=['POST'])
def upload_images():
    """上传多张图片"""
    try:
        if 'images' not in request.files:
            return jsonify({'error': '没有选择文件'}), 400
        
        files = request.files.getlist('images')
        if not files or all(file.filename == '' for file in files):
            return jsonify({'error': '没有选择文件'}), 400
        
        upload_folder = ensure_upload_folder()
        uploaded_files = []
        
        for file in files:
            if file and file.filename != '' and allowed_file(file.filename):
                # 生成唯一文件名
                file_ext = file.filename.rsplit('.', 1)[1].lower()
                unique_filename = f"{uuid.uuid4().hex}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_ext}"
                
                # 保存文件
                file_path = os.path.join(upload_folder, unique_filename)
                file.save(file_path)
                
                # 生成访问URL
                file_url = f"/static/uploads/{unique_filename}"
                uploaded_files.append({
                    'filename': unique_filename,
                    'url': file_url,
                    'original_name': file.filename
                })
        
        if not uploaded_files:
            return jsonify({'error': '没有有效的图片文件'}), 400
        
        return jsonify({
            'message': f'成功上传 {len(uploaded_files)} 张图片',
            'files': uploaded_files
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'上传失败: {str(e)}'}), 500

@books_bp.route('/api/upload/image', methods=['POST'])
def upload_single_image():
    """上传单张图片"""
    try:
        if 'image' not in request.files:
            return jsonify({'error': '没有选择文件'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': '没有选择文件'}), 400
        
        if file and allowed_file(file.filename):
            upload_folder = ensure_upload_folder()
            
            # 生成唯一文件名
            file_ext = file.filename.rsplit('.', 1)[1].lower()
            unique_filename = f"{uuid.uuid4().hex}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_ext}"
            
            # 保存文件
            file_path = os.path.join(upload_folder, unique_filename)
            file.save(file_path)
            
            # 生成访问URL
            file_url = f"/static/uploads/{unique_filename}"
            
            return jsonify({
                'message': '图片上传成功',
                'filename': unique_filename,
                'url': file_url,
                'original_name': file.filename
            }), 200
        else:
            return jsonify({'error': '不支持的文件类型'}), 400
            
    except Exception as e:
        return jsonify({'error': f'上传失败: {str(e)}'}), 500

# 导出书籍数据为TXT
@books_bp.route('/api/books/export', methods=['GET'])
def export_books():
    try:
        # 获取所有书籍数据
        books = Book.query.all()
        
        # 构建文本内容
        content_lines = []
        
        # 添加表头
        content_lines.append("书籍数据导出")
        content_lines.append("=" * 50)
        content_lines.append("")
        
        # 添加列标题
        header = f"{'ID':<5} {'书名':<20} {'作者':<15} {'分类':<10} {'价格':<8} {'库存':<6} {'创建时间':<20} 描述"
        content_lines.append(header)
        content_lines.append("-" * 100)
        
        # 添加数据行
        if books:
            for book in books:
                # 安全获取属性值
                book_id = str(book.id) if book.id else "N/A"
                title = book.title if book.title else "无标题"
                author = book.author if book.author else "未知作者"
                category = book.category.value if hasattr(book, 'category') and book.category else "未分类"
                price = f"{book.price:.2f}" if book.price is not None else "0.00"
                stock = str(book.stock) if book.stock is not None else "0"
                create_time = book.create_time.strftime('%Y-%m-%d %H:%M:%S') if hasattr(book, 'create_time') and book.create_time else "未知时间"
                description = (book.description[:30] + "...") if book.description and len(book.description) > 30 else (book.description or "无描述")
                
                # 格式化行数据
                row = f"{book_id:<5} {title:<20} {author:<15} {category:<10} {price:<8} {stock:<6} {create_time:<20} {description}"
                content_lines.append(row)
        else:
            content_lines.append("暂无书籍数据")
        
        # 添加统计信息
        content_lines.append("")
        content_lines.append("-" * 100)
        content_lines.append(f"总计: {len(books)} 本书籍")
        content_lines.append(f"导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # 合并所有行
        content = "\n".join(content_lines)
        
        # 创建响应
        response = make_response(content)
        
        # 设置响应头 - 使用英文文件名避免编码问题
        filename = f"books_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        response.headers['Content-Type'] = 'text/plain; charset=utf-8'
        response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
        response.headers['Content-Length'] = len(content.encode('utf-8'))
        
        return response
        
    except Exception as e:
        print(f"导出错误: {str(e)}")  # 添加日志
        return jsonify({'error': f'导出失败: {str(e)}'}), 500
