from app import app
from models import (
    db, User, Book, BookImage, Address, Order, OrderItem, 
    CartItem, ViewingHistory, Promotion, BookPromotion, AfterSale
)
import json
from datetime import datetime
from decimal import Decimal
import os

def serialize_datetime(obj):
    """JSON序列化datetime和decimal对象"""
    if isinstance(obj, datetime):
        return obj.isoformat()
    elif isinstance(obj, Decimal):
        return float(obj)  # 将Decimal转换为float
    raise TypeError(f"Object of type {type(obj)} is not JSON serializable")

def export_table_data(model_class, table_name):
    """导出指定表的数据"""
    try:
        records = model_class.query.all()
        data = []
        
        for record in records:
            record_dict = {}
            for column in model_class.__table__.columns:
                value = getattr(record, column.name)
                # 处理枚举类型
                if hasattr(value, 'value'):
                    value = value.value
                record_dict[column.name] = value
            data.append(record_dict)
        
        print(f"✓ 导出 {table_name}: {len(data)} 条记录")
        return data
    except Exception as e:
        print(f"✗ 导出 {table_name} 失败: {str(e)}")
        return []

def export_all_data():
    """导出所有数据"""
    with app.app_context():
        print("开始导出数据库数据...")
        
        # 定义要导出的表和对应的模型
        tables_to_export = [
            (User, 'users'),
            (Book, 'books'),
            (BookImage, 'book_images'),
            (Address, 'addresses'),
            (Order, 'orders'),
            (OrderItem, 'order_items'),
            (CartItem, 'cart_items'),
            (ViewingHistory, 'viewing_history'),
            (Promotion, 'promotions'),
            (BookPromotion, 'book_promotions'),
            (AfterSale, 'after_sales')
        ]
        
        # 导出所有表数据
        all_data = {}
        total_records = 0
        
        for model_class, table_name in tables_to_export:
            table_data = export_table_data(model_class, table_name)
            all_data[table_name] = table_data
            total_records += len(table_data)
        
        # 添加导出元信息
        export_info = {
            'export_time': datetime.now().isoformat(),
            'total_tables': len(tables_to_export),
            'total_records': total_records,
            'tables': list(all_data.keys())
        }
        
        # 构建最终的导出数据
        export_data = {
            'export_info': export_info,
            'data': all_data
        }
        
        # 生成文件名
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'data_export_{timestamp}.json'
        filepath = os.path.join(os.path.dirname(__file__), filename)
        
        # 保存到文件
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2, default=serialize_datetime)
            
            print(f"\n导出完成！")
            print(f"文件路径: {filepath}")
            print(f"总表数: {export_info['total_tables']}")
            print(f"总记录数: {export_info['total_records']}")
            print(f"文件大小: {os.path.getsize(filepath) / 1024:.2f} KB")
            
            return filepath
            
        except Exception as e:
            print(f"保存文件失败: {str(e)}")
            return None

def print_data_summary():
    """打印数据库数据概览"""
    with app.app_context():
        print("\n=== 数据库数据概览 ===")
        
        tables_info = [
            (User, '用户'),
            (Book, '书籍'),
            (BookImage, '书籍图片'),
            (Address, '地址'),
            (Order, '订单'),
            (OrderItem, '订单项'),
            (CartItem, '购物车'),
            (ViewingHistory, '浏览历史'),
            (Promotion, '促销活动'),
            (BookPromotion, '书籍促销'),
            (AfterSale, '售后申请')
        ]
        
        for model_class, table_desc in tables_info:
            try:
                count = model_class.query.count()
                print(f"{table_desc}: {count} 条记录")
            except Exception as e:
                print(f"{table_desc}: 查询失败 - {str(e)}")

if __name__ == '__main__':
    # 打印数据概览
    print_data_summary()
    
    # 执行导出
    result = export_all_data()
    
    if result:
        print(f"\n数据导出成功！文件保存在: {result}")
    else:
        print("\n数据导出失败！")