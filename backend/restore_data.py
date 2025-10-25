#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据恢复脚本 - 从JSON备份文件恢复数据
"""

import json
import sys
from datetime import datetime
from app import app
from models import db, Book, User, Address, CartItem, Promotion, ViewingHistory, BookImage, BookPromotion, BookCategory, PromotionType

def restore_data(backup_filename):
    """从备份文件恢复数据"""
    with app.app_context():
        try:
            # 读取备份文件
            print(f"读取备份文件: {backup_filename}")
            with open(backup_filename, 'r', encoding='utf-8') as f:
                backup_data = json.load(f)
            
            print(f"备份时间: {backup_data['backup_time']}")
            
            # 恢复书籍数据
            print("恢复书籍数据...")
            for book_data in backup_data['books']:
                book = Book(
                    id=book_data['id'],
                    title=book_data['title'],
                    author=book_data['author'],
                    description=book_data['description'],
                    price=book_data['price'],
                    stock=book_data['stock'],
                    category=BookCategory(book_data['category']) if book_data['category'] else BookCategory.FICTION,
                    create_time=datetime.fromisoformat(book_data['create_time']) if book_data['create_time'] else None
                )
                db.session.merge(book)  # 使用merge而不是add，避免主键冲突
            
            # 恢复用户数据
            print("恢复用户数据...")
            for user_data in backup_data['users']:
                user = User(
                    id=user_data['id'],
                    admin=user_data['admin'],
                    username=user_data['username'],
                    email=user_data['email'],
                    password=user_data['password']
                )
                db.session.merge(user)
            
            # 恢复地址数据
            print("恢复地址数据...")
            for address_data in backup_data['addresses']:
                address = Address(
                    id=address_data['id'],
                    user_id=address_data['user_id'],
                    recipient_name=address_data['recipient_name'],
                    phone=address_data['phone'],
                    province=address_data['province'],
                    city=address_data['city'],
                    district=address_data['district'],
                    detailed_address=address_data['detailed_address'],
                    postal_code=address_data['postal_code'],
                    is_default=address_data['is_default'],
                    create_time=datetime.fromisoformat(address_data['create_time']) if address_data['create_time'] else None
                )
                db.session.merge(address)
            
            # 恢复购物车数据
            print("恢复购物车数据...")
            for cart_data in backup_data['cart_items']:
                cart_item = CartItem(
                    id=cart_data['id'],
                    user_id=cart_data['user_id'],
                    book_id=cart_data['book_id'],
                    quantity=cart_data['quantity'],
                    create_time=datetime.fromisoformat(cart_data['create_time']) if cart_data['create_time'] else None
                )
                db.session.merge(cart_item)
            
            # 恢复促销数据
            print("恢复促销数据...")
            for promo_data in backup_data['promotions']:
                promotion = Promotion(
                    id=promo_data['id'],
                    name=promo_data['name'],
                    description=promo_data['description'],
                    type=PromotionType(promo_data['type']) if promo_data['type'] else PromotionType.DISCOUNT,
                    value=promo_data['value'],
                    create_time=datetime.fromisoformat(promo_data['create_time']) if promo_data['create_time'] else None
                )
                db.session.merge(promotion)
            
            # 恢复浏览历史数据
            print("恢复浏览历史数据...")
            for history_data in backup_data['viewing_history']:
                history = ViewingHistory(
                    id=history_data['id'],
                    user_id=history_data['user_id'],
                    book_id=history_data['book_id'],
                    viewed_at=datetime.fromisoformat(history_data['viewed_at']) if history_data['viewed_at'] else None
                )
                db.session.merge(history)
            
            # 恢复书籍图片数据
            print("恢复书籍图片数据...")
            for image_data in backup_data['book_images']:
                image = BookImage(
                    image_id=image_data['image_id'],
                    book_id=image_data['book_id'],
                    image_url=image_data['image_url'],
                    sort_order=image_data['sort_order'],
                    create_time=datetime.fromisoformat(image_data['create_time']) if image_data['create_time'] else None
                )
                db.session.merge(image)
            
            # 恢复书籍促销关联数据
            print("恢复书籍促销关联数据...")
            for book_promo_data in backup_data['book_promotions']:
                book_promo = BookPromotion(
                    id=book_promo_data['id'],
                    book_id=book_promo_data['book_id'],
                    promotion_id=book_promo_data['promotion_id'],
                    start_time=datetime.fromisoformat(book_promo_data['start_time']) if book_promo_data['start_time'] else None,
                    end_time=datetime.fromisoformat(book_promo_data['end_time']) if book_promo_data['end_time'] else None,
                    is_active=book_promo_data['is_active'],
                    create_time=datetime.fromisoformat(book_promo_data['create_time']) if book_promo_data['create_time'] else None
                )
                db.session.merge(book_promo)
            
            # 提交所有更改
            db.session.commit()
            
            print("\n数据恢复完成！")
            print(f"恢复统计:")
            print(f"  - 书籍: {len(backup_data['books'])}")
            print(f"  - 用户: {len(backup_data['users'])}")
            print(f"  - 地址: {len(backup_data['addresses'])}")
            print(f"  - 购物车项目: {len(backup_data['cart_items'])}")
            print(f"  - 促销: {len(backup_data['promotions'])}")
            print(f"  - 浏览历史: {len(backup_data['viewing_history'])}")
            print(f"  - 书籍图片: {len(backup_data['book_images'])}")
            print(f"  - 书籍促销关联: {len(backup_data['book_promotions'])}")
            
        except Exception as e:
            print(f"恢复数据时出错: {e}")
            db.session.rollback()
            raise

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("用法: python restore_data.py <backup_filename>")
        sys.exit(1)
    
    backup_filename = sys.argv[1]
    restore_data(backup_filename)