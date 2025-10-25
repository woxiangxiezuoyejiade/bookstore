#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据备份脚本 - 备份除了orders和order_items表之外的所有数据
"""

import json
from datetime import datetime
from app import app
from models import db, Book, User, Address, CartItem, Promotion, ViewingHistory, BookImage, BookPromotion

def backup_data():
    """备份所有数据到JSON文件"""
    with app.app_context():
        backup_data = {
            'backup_time': datetime.now().isoformat(),
            'books': [],
            'users': [],
            'addresses': [],
            'cart_items': [],
            'promotions': [],
            'viewing_history': [],
            'book_images': [],
            'book_promotions': []
        }
        
        # 备份书籍数据
        print("备份书籍数据...")
        for book in Book.query.all():
            backup_data['books'].append({
                'id': book.id,
                'title': book.title,
                'author': book.author,
                'description': book.description,
                'price': book.price,
                'stock': book.stock,
                'category': book.category.value if book.category else None,
                'create_time': book.create_time.isoformat() if book.create_time else None
            })
        
        # 备份用户数据
        print("备份用户数据...")
        for user in User.query.all():
            backup_data['users'].append({
                'id': user.id,
                'admin': user.admin,
                'username': user.username,
                'email': user.email,
                'password': user.password  # 注意：密码已经是加密的
            })
        
        # 备份地址数据
        print("备份地址数据...")
        for address in Address.query.all():
            backup_data['addresses'].append({
                'id': address.id,
                'user_id': address.user_id,
                'recipient_name': address.recipient_name,
                'phone': address.phone,
                'province': address.province,
                'city': address.city,
                'district': address.district,
                'detailed_address': address.detailed_address,
                'postal_code': address.postal_code,
                'is_default': address.is_default,
                'create_time': address.create_time.isoformat() if address.create_time else None
            })
        
        # 备份购物车数据
        print("备份购物车数据...")
        for cart_item in CartItem.query.all():
            backup_data['cart_items'].append({
                'id': cart_item.id,
                'user_id': cart_item.user_id,
                'book_id': cart_item.book_id,
                'quantity': cart_item.quantity,
                'create_time': cart_item.create_time.isoformat() if cart_item.create_time else None
            })
        
        # 备份促销数据
        print("备份促销数据...")
        for promotion in Promotion.query.all():
            backup_data['promotions'].append({
                'id': promotion.id,
                'name': promotion.name,
                'description': promotion.description,
                'type': promotion.type.value if promotion.type else None,
                'value': promotion.value,
                'create_time': promotion.create_time.isoformat() if promotion.create_time else None
            })
        
        # 备份浏览历史数据
        print("备份浏览历史数据...")
        for history in ViewingHistory.query.all():
            backup_data['viewing_history'].append({
                'id': history.id,
                'user_id': history.user_id,
                'book_id': history.book_id,
                'viewed_at': history.viewed_at.isoformat() if history.viewed_at else None
            })
        
        # 备份书籍图片数据
        print("备份书籍图片数据...")
        for image in BookImage.query.all():
            backup_data['book_images'].append({
                'image_id': image.image_id,
                'book_id': image.book_id,
                'image_url': image.image_url,
                'sort_order': image.sort_order,
                'create_time': image.create_time.isoformat() if image.create_time else None
            })
        
        # 备份书籍促销关联数据
        print("备份书籍促销关联数据...")
        for book_promo in BookPromotion.query.all():
            backup_data['book_promotions'].append({
                'id': book_promo.id,
                'book_id': book_promo.book_id,
                'promotion_id': book_promo.promotion_id,
                'start_time': book_promo.start_time.isoformat() if book_promo.start_time else None,
                'end_time': book_promo.end_time.isoformat() if book_promo.end_time else None,
                'is_active': book_promo.is_active,
                'create_time': book_promo.create_time.isoformat() if book_promo.create_time else None
            })
        
        # 保存到文件
        backup_filename = f'data_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        with open(backup_filename, 'w', encoding='utf-8') as f:
            json.dump(backup_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n数据备份完成！")
        print(f"备份文件: {backup_filename}")
        print(f"备份统计:")
        print(f"  - 书籍: {len(backup_data['books'])}")
        print(f"  - 用户: {len(backup_data['users'])}")
        print(f"  - 地址: {len(backup_data['addresses'])}")
        print(f"  - 购物车项目: {len(backup_data['cart_items'])}")
        print(f"  - 促销: {len(backup_data['promotions'])}")
        print(f"  - 浏览历史: {len(backup_data['viewing_history'])}")
        print(f"  - 书籍图片: {len(backup_data['book_images'])}")
        print(f"  - 书籍促销关联: {len(backup_data['book_promotions'])}")
        
        return backup_filename

if __name__ == '__main__':
    backup_data()