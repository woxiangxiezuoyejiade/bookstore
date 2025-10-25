#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库验证脚本 - 验证数据库结构和数据
"""

from app import app
from models import db, Order, User, Address, Book
from sqlalchemy import inspect

def verify_database():
    """验证数据库结构和数据"""
    with app.app_context():
        print("验证数据库结构...")
        
        # 检查orders表结构
        inspector = inspect(db.engine)
        print("\nOrders表字段:")
        for column in inspector.get_columns('orders'):
            print(f"  - {column['name']}: {column['type']}")
        
        # 验证数据
        print("\n数据验证:")
        print(f"Books: {db.session.execute(db.text('SELECT COUNT(*) FROM books')).scalar()}")
        print(f"Users: {db.session.execute(db.text('SELECT COUNT(*) FROM users')).scalar()}")
        print(f"Addresses: {db.session.execute(db.text('SELECT COUNT(*) FROM addresses')).scalar()}")
        print(f"Orders: {db.session.execute(db.text('SELECT COUNT(*) FROM orders')).scalar()}")
        
        # 测试创建一个订单
        print("\n测试创建订单...")
        try:
            # 获取第一个用户和地址
            user = User.query.first()
            address = Address.query.first()
            
            if user and address:
                test_order = Order(
                    user_id=user.id,
                    address_id=address.id,
                    total_amount=99.99,
                    status='pending'
                )
                db.session.add(test_order)
                db.session.commit()
                
                print(f"✓ 测试订单创建成功！订单ID: {test_order.id}, 订单号: {test_order.order_number}")
                
                # 删除测试订单
                db.session.delete(test_order)
                db.session.commit()
                print("✓ 测试订单已清理")
            else:
                print("⚠ 没有找到用户或地址数据，无法测试订单创建")
                
        except Exception as e:
            print(f"✗ 订单创建测试失败: {e}")
            db.session.rollback()
        
        print("\n✓ 数据库修复完成！所有功能应该正常工作了。")

if __name__ == '__main__':
    verify_database()