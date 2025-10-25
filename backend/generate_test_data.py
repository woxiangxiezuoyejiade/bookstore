from app import app
from models import (
    db, User, Book, Address, Order, OrderItem, 
    CartItem, AfterSale
)
import random
from datetime import datetime, timezone, timedelta
from decimal import Decimal

def generate_test_data():
    """生成测试数据：100条订单、购物车和售后数据"""
    with app.app_context():
        print("开始生成测试数据...")
        
        # 获取现有数据
        users = User.query.all()
        books = Book.query.all()
        addresses = Address.query.all()
        
        if not users or not books or not addresses:
            print("错误：缺少基础数据（用户、书籍或地址）")
            return
        
        print(f"找到 {len(users)} 个用户，{len(books)} 本书籍，{len(addresses)} 个地址")
        
        # 生成订单状态列表
        order_statuses = ['pending', 'paid', 'shipped', 'completed', 'cancelled']
        order_status_weights = [10, 30, 25, 30, 5]  # 权重分布
        
        # 生成售后类型和状态
        after_sale_types = ['refund', 'exchange', 'refund_only']
        after_sale_statuses = ['pending', 'approved', 'rejected', 'completed']
        after_sale_reasons = [
            '商品质量问题',
            '商品与描述不符',
            '收到商品损坏',
            '不喜欢商品',
            '尺寸不合适',
            '发错商品',
            '商品有瑕疵',
            '包装破损'
        ]
        
        generated_orders = []
        generated_cart_items = []
        generated_after_sales = []
        
        try:
            # 生成100个订单
            print("\n生成订单数据...")
            for i in range(200):
                user = random.choice(users)
                address = random.choice([addr for addr in addresses if addr.user_id == user.id] or addresses)
                
                # 随机选择1-5本书
                order_books = random.sample(books, random.randint(1, min(5, len(books))))
                
                # 计算订单总金额
                total_amount = 0
                order_items_data = []
                
                for book in order_books:
                    quantity = random.randint(1, 3)
                    # 使用促销价格或原价
                    price = book.promotion_price if hasattr(book, 'promotion_price') else book.price
                    total_amount += price * quantity
                    order_items_data.append({
                        'book': book,
                        'quantity': quantity,
                        'price': price
                    })
                
                # 创建订单
                order_status = random.choices(order_statuses, weights=order_status_weights)[0]
                created_time = datetime.now(timezone.utc) - timedelta(
                    days=random.randint(1, 90),
                    hours=random.randint(0, 23),
                    minutes=random.randint(0, 59)
                )
                
                order = Order(
                    user_id=user.id,
                    address_id=address.id,
                    total_amount=round(total_amount, 2),
                    status=order_status,
                    created_at=created_time,
                    updated_at=created_time + timedelta(hours=random.randint(1, 48))
                )
                
                db.session.add(order)
                db.session.flush()  # 获取订单ID
                
                # 创建订单项
                for item_data in order_items_data:
                    order_item = OrderItem(
                        order_id=order.id,
                        book_id=item_data['book'].id,
                        quantity=item_data['quantity'],
                        price=item_data['price']
                    )
                    db.session.add(order_item)
                
                generated_orders.append(order)
                
                # 为已完成的订单生成售后申请（30%概率）
                if order_status == 'completed' and random.random() < 0.5:
                    after_sale_type = random.choice(after_sale_types)
                    after_sale_status = random.choices(
                        after_sale_statuses, 
                        weights=[20, 40, 10, 30]
                    )[0]
                    
                    # 计算退款金额
                    refund_amount = None
                    if after_sale_type in ['refund', 'refund_only']:
                        refund_amount = Decimal(str(round(total_amount * random.uniform(0.5, 1.0), 2)))
                    
                    after_sale = AfterSale(
                        order_id=order.id,
                        user_id=user.id,
                        type=after_sale_type,
                        reason=random.choice(after_sale_reasons),
                        status=after_sale_status,
                        admin_note='系统生成的测试数据' if after_sale_status != 'pending' else None,
                        refund_amount=refund_amount,
                        created_at=created_time + timedelta(days=random.randint(1, 30)),
                        updated_at=datetime.now(timezone.utc)
                    )
                    
                    db.session.add(after_sale)
                    generated_after_sales.append(after_sale)
            
            # 生成购物车数据
            print("生成购物车数据...")
            for i in range(60):  # 生成50个购物车项目
                user = random.choice(users)
                book = random.choice(books)
                
                # 检查是否已存在相同的购物车项目
                existing_cart_item = CartItem.query.filter_by(
                    user_id=user.id, 
                    book_id=book.id
                ).first()
                
                if not existing_cart_item:
                    cart_item = CartItem(
                        user_id=user.id,
                        book_id=book.id,
                        quantity=random.randint(1, 5),
                        create_time=datetime.now(timezone.utc) - timedelta(
                            days=random.randint(0, 30),
                            hours=random.randint(0, 23)
                        )
                    )
                    
                    db.session.add(cart_item)
                    generated_cart_items.append(cart_item)
            
            # 提交所有更改
            db.session.commit()
            
            print(f"\n✓ 成功生成数据：")
            print(f"  - 订单：{len(generated_orders)} 条")
            print(f"  - 购物车项目：{len(generated_cart_items)} 条")
            print(f"  - 售后申请：{len(generated_after_sales)} 条")
            
            # 统计订单状态分布
            status_count = {}
            for order in generated_orders:
                status_count[order.status] = status_count.get(order.status, 0) + 1
            
            print(f"\n订单状态分布：")
            for status, count in status_count.items():
                print(f"  - {status}: {count} 条")
            
            # 统计售后状态分布
            if generated_after_sales:
                after_sale_status_count = {}
                for after_sale in generated_after_sales:
                    after_sale_status_count[after_sale.status] = after_sale_status_count.get(after_sale.status, 0) + 1
                
                print(f"\n售后状态分布：")
                for status, count in after_sale_status_count.items():
                    print(f"  - {status}: {count} 条")
            
            return True
            
        except Exception as e:
            db.session.rollback()
            print(f"生成数据时发生错误: {str(e)}")
            return False

def print_current_stats():
    """打印当前数据统计"""
    with app.app_context():
        print("\n=== 当前数据统计 ===")
        
        stats = [
            (User, '用户'),
            (Book, '书籍'),
            (Address, '地址'),
            (Order, '订单'),
            (OrderItem, '订单项'),
            (CartItem, '购物车'),
            (AfterSale, '售后申请')
        ]
        
        for model_class, name in stats:
            try:
                count = model_class.query.count()
                print(f"{name}: {count} 条记录")
            except Exception as e:
                print(f"{name}: 查询失败 - {str(e)}")

if __name__ == '__main__':
    print("数据生成脚本")
    print("=" * 50)
    
    # 打印生成前的统计
    print_current_stats()
    
    # 生成测试数据
    result = generate_test_data()
    
    if result:
        print("\n" + "=" * 50)
        print("数据生成完成！")
        
        # 打印生成后的统计
        print_current_stats()
    else:
        print("\n数据生成失败！")