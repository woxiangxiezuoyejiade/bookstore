from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
import enum

db = SQLAlchemy()


class BookCategory(enum.Enum):
    FICTION = "小说"
    SCIENCE_FICTION = "科幻"
    FANTASY = "奇幻"
    MYSTERY = "悬疑"
    BIOGRAPHY = "传记"
    HISTORY = "历史"
    TECHNOLOGY = "科技"
    PHILOSOPHY = "哲学"


class PromotionType(enum.Enum):
    DISCOUNT = "discount"
    SPECIAL_PRICE = "special_price"

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    admin = db.Column(db.Boolean, default=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    orders = db.relationship('Order', backref='user', lazy=True)
    cart_items = db.relationship('CartItem', backref='user', lazy=True)
    viewing_history = db.relationship('ViewingHistory', backref='user', lazy=True, cascade='all, delete-orphan')


    def __repr__(self):
        return f'<User {self.username}>'

class Book(db.Model):
    __tablename__ = 'books'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False, index=True)  # 添加索引用于标题搜索
    author = db.Column(db.String(100), nullable=False, index=True)  # 添加索引用于作者搜索
    description = db.Column(db.Text, nullable=True)
    price = db.Column(db.Float, nullable=False, index=True)  # 添加索引用于价格排序
    stock = db.Column(db.Integer, nullable=False, default=0, index=True)  # 添加索引用于库存查询
    category = db.Column(db.Enum(BookCategory), nullable=False, default=BookCategory.FICTION, index=True)  # 添加索引用于分类查询
    create_time = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)  # 添加索引用于时间排序
    order_items = db.relationship('OrderItem', backref='book', lazy=True)
    cart_items = db.relationship('CartItem', backref='book', lazy=True)
    images = db.relationship('BookImage', backref='book', lazy=True, cascade='all, delete-orphan')
    promotions = db.relationship('BookPromotion', backref='book', lazy=True, cascade='all, delete-orphan')
    
    # 添加复合索引用于常见的查询组合
    __table_args__ = (
        db.Index('idx_book_category_price', 'category', 'price'),  # 分类+价格索引
        db.Index('idx_book_author_title', 'author', 'title'),      # 作者+标题索引
        db.Index('idx_book_stock_category', 'stock', 'category'),  # 库存+分类索引
        db.Index('idx_book_create_time_category', 'create_time', 'category'),  # 创建时间+分类索引
    )

    @property
    def image_url(self):
        # 封面图片
        image = BookImage.query.filter_by(book_id=self.id).order_by(BookImage.sort_order.asc()).first()
        return image.image_url if image else None
    
    @property
    def all_images(self):
        """获取所有图片，按排序顺序返回"""
        images = BookImage.query.filter_by(book_id=self.id).order_by(BookImage.sort_order.asc()).all()
        return [{'id': img.image_id, 'url': img.image_url, 'sort_order': img.sort_order} for img in images]
    
    @property
    def current_promotion(self):
        """获取当前有效的促销策略"""
        now = datetime.now(timezone.utc)
        promotion = BookPromotion.query.filter(
            BookPromotion.book_id == self.id,
            BookPromotion.start_time <= now,
            BookPromotion.end_time >= now,
            BookPromotion.is_active == True
        ).order_by(BookPromotion.create_time.desc()).first()
        return promotion
    
    @property
    def promotion_price(self):
        """计算促销后的价格"""
        promotion = self.current_promotion
        if not promotion:
            return self.price
        
        if promotion.promotion.type == PromotionType.DISCOUNT:
            # 折扣，例如 0.8 表示 8 折
            return round(self.price * float(promotion.promotion.value), 2)
        elif promotion.promotion.type == PromotionType.SPECIAL_PRICE:
            # 特价，直接返回特价值
            return float(promotion.promotion.value)
        else:
            # 其他促销类型不直接影响单价
            return self.price

    def __repr__(self):
        return f'<Book {self.title}>'

class BookImage(db.Model):
    __tablename__ = "book_images"
    image_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    image_url = db.Column(db.String(200), nullable=False)
    sort_order = db.Column(db.Integer, default=0, index=True)  # 添加排序字段
    create_time = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))  # 添加创建时间

class Address(db.Model):
    __tablename__ = 'addresses'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    recipient_name = db.Column(db.String(50), nullable=False)  # 收件人姓名
    phone = db.Column(db.String(20), nullable=False)  # 手机号
    province = db.Column(db.String(50), nullable=False)  # 省份
    city = db.Column(db.String(50), nullable=False)  # 城市
    district = db.Column(db.String(50), nullable=False)  # 区县
    detailed_address = db.Column(db.String(200), nullable=False)  # 详细地址
    postal_code = db.Column(db.String(10), nullable=True)  # 邮政编码
    is_default = db.Column(db.Boolean, default=False)  # 是否为默认地址
    create_time = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # 添加与User的关系
    user = db.relationship('User', backref=db.backref('addresses', lazy=True, cascade='all, delete-orphan'))
    
    @property
    def full_address(self):
        """获取完整地址字符串"""
        return f"{self.province}{self.city}{self.district}{self.detailed_address}"
    
    def __repr__(self):
        return f'<Address {self.recipient_name} - {self.full_address}>'

class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True)
    # order_number = db.Column(db.String(32), unique=True, nullable=False, index=True)  # 订单号
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    address_id = db.Column(db.Integer, db.ForeignKey('addresses.id'), nullable=False)  # 添加地址关联
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='pending')
    # pending, paid, shipped, completed, cancelled
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    items = db.relationship('OrderItem', backref='order', lazy=True, cascade='all, delete-orphan')
    
    # 添加与Address的关系
    address = db.relationship('Address', backref='orders', lazy=True)
    
    @property
    def order_number(self):
        """基于ID生成订单号"""
        return str(self.id).zfill(8)

    def __repr__(self):
        return f'<Order {self.id}>'

class OrderItem(db.Model):
    __tablename__ = 'order_items'
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)  # Price at the time of purchase

    def __repr__(self):
        return f'<OrderItem {self.id}>'

class CartItem(db.Model):
    __tablename__ = 'cart_items'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    create_time = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<CartItem {self.id}>'

class ViewingHistory(db.Model):
    __tablename__ = 'viewing_history'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False, index=True)
    viewed_at = db.Column(db.DateTime, server_default=db.func.now())
    
    # 添加与Book的关系
    book = db.relationship('Book', backref='viewing_history', lazy=True)
    
    # 添加唯一约束，确保同一用户对同一本书只有一条记录
    __table_args__ = (
        db.UniqueConstraint('user_id', 'book_id', name='unique_user_book_view'),
    )
    
    def __repr__(self):
        return f'<ViewingHistory {self.id}>'


class Promotion(db.Model):
    __tablename__ = 'promotions'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    type = db.Column(db.Enum(PromotionType), nullable=False)
    value = db.Column(db.String(50), nullable=False)  # 根据类型不同，值的含义不同
    create_time = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    book_promotions = db.relationship('BookPromotion', backref='promotion', lazy=True)
    
    def __repr__(self):
        return f'<Promotion {self.name}>'


class BookPromotion(db.Model):
    __tablename__ = 'book_promotions'
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    promotion_id = db.Column(db.Integer, db.ForeignKey('promotions.id'), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    end_time = db.Column(db.DateTime, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    create_time = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    def __repr__(self):
        return f'<BookPromotion {self.id}>'

class AfterSale(db.Model):
    __tablename__ = 'after_sales'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    type = db.Column(db.String(20), nullable=False)  # 'refund', 'exchange', 'refund_only'
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='pending')  # 'pending', 'approved', 'rejected', 'completed'
    admin_note = db.Column(db.Text)  # 管理员备注
    refund_amount = db.Column(db.Numeric(10, 2))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    order = db.relationship('Order', backref='after_sales')
    user = db.relationship('User', backref='after_sales')
    
    def __repr__(self):
        return f'<AfterSale {self.id}>'
