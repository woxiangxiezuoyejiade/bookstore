from flask import Flask, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os



# 导入蓝图
from blueprints.auth import auth_bp
from blueprints.books import books_bp
from blueprints.cart import cart_bp
from blueprints.orders import orders_bp
from blueprints.promotions import promotions_bp
from blueprints.viewing_history import viewing_history_bp
from blueprints.addresses import addresses_bp
from blueprints.after_sale import after_sale_bp
from models import db, User, Book, BookCategory

app = Flask(__name__)

basedir = os.path.abspath(os.path.dirname(__file__))
instance_path = os.path.join(os.path.dirname(basedir), 'instance')
db_path = os.path.join(instance_path, 'bookstore.db')

# 确保 instance 目录存在
if not os.path.exists(instance_path):
    os.makedirs(instance_path)

app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-secret-key-here'



# 配置文件上传
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# 初始化扩展
db.init_app(app)
CORS(app)

# 注册蓝图
app.register_blueprint(auth_bp)
app.register_blueprint(books_bp)
app.register_blueprint(cart_bp)
app.register_blueprint(orders_bp)
app.register_blueprint(promotions_bp)
app.register_blueprint(viewing_history_bp)
app.register_blueprint(addresses_bp)
app.register_blueprint(after_sale_bp)

# 静态文件服务
@app.route('/static/uploads/<filename>')
def uploaded_file(filename):
    """提供上传文件的静态访问"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# 根路由
@app.route('/')
def hello_world():
    return 'Hello World!'

def createBooks():
    """创建示例书籍数据"""
    with app.app_context():

        if Book.query.count() > 0:
            print("数据库中已经存在书籍数据，不再创建。")
            return

        # 定义书籍数据
        books_data = [
            # 小说类
            {"title": "红楼梦", "author": "曹雪芹", "description": "中国古典四大名著之一，描写贾宝玉、林黛玉等人的爱情悲剧。", "price": 45.0, "stock": 100, "category": BookCategory.FICTION},
            {"title": "西游记", "author": "吴承恩", "description": "讲述孙悟空保护唐僧西天取经的神话故事。", "price": 42.0, "stock": 120, "category": BookCategory.FICTION},
            {"title": "水浒传", "author": "施耐庵", "description": "描写108位梁山好汉的英雄传奇故事。", "price": 40.0, "stock": 90, "category": BookCategory.FICTION},
            {"title": "三国演义", "author": "罗贯中", "description": "以三国时期为背景的历史演义小说。", "price": 38.0, "stock": 110, "category": BookCategory.FICTION},
            {"title": "平凡的世界", "author": "路遥", "description": "描写改革开放初期农村青年奋斗历程的现实主义小说。", "price": 35.0, "stock": 80, "category": BookCategory.FICTION},
            {"title": "活着", "author": "余华", "description": "讲述一个人一生的苦难历程，展现生命的坚韧。", "price": 32.0, "stock": 95, "category": BookCategory.FICTION},
            {"title": "围城", "author": "钱钟书", "description": "以幽默讽刺的笔调描写知识分子的生活。", "price": 36.0, "stock": 75, "category": BookCategory.FICTION},
            
            # 科幻类
            {"title": "三体", "author": "刘慈欣", "description": "描述地球文明与三体文明接触的科幻史诗。", "price": 48.0, "stock": 150, "category": BookCategory.SCIENCE_FICTION},
            {"title": "黑暗森林", "author": "刘慈欣", "description": "三体系列第二部，揭示宇宙文明间的黑暗法则。", "price": 50.0, "stock": 130, "category": BookCategory.SCIENCE_FICTION},
            {"title": "死神永生", "author": "刘慈欣", "description": "三体系列完结篇，探讨文明的终极命运。", "price": 52.0, "stock": 125, "category": BookCategory.SCIENCE_FICTION},
            {"title": "流浪地球", "author": "刘慈欣", "description": "地球面临太阳危机，人类带着地球流浪宇宙。", "price": 35.0, "stock": 100, "category": BookCategory.SCIENCE_FICTION},
            {"title": "银河系漫游指南", "author": "道格拉斯·亚当斯", "description": "幽默的太空冒险科幻小说。", "price": 42.0, "stock": 85, "category": BookCategory.SCIENCE_FICTION},
            {"title": "基地", "author": "艾萨克·阿西莫夫", "description": "描述银河帝国衰落与基地崛起的科幻经典。", "price": 45.0, "stock": 90, "category": BookCategory.SCIENCE_FICTION},
            {"title": "沙丘", "author": "弗兰克·赫伯特", "description": "在沙漠星球上展开的政治与宗教斗争。", "price": 55.0, "stock": 70, "category": BookCategory.SCIENCE_FICTION},
            
            # 奇幻类
            {"title": "魔戒：护戒使者", "author": "J.R.R.托尔金", "description": "中土世界的奇幻冒险史诗第一部。", "price": 58.0, "stock": 80, "category": BookCategory.FANTASY},
            {"title": "哈利·波特与魔法石", "author": "J.K.罗琳", "description": "小巫师哈利·波特的魔法世界冒险开始。", "price": 39.0, "stock": 200, "category": BookCategory.FANTASY},
            {"title": "权力的游戏", "author": "乔治·R·R·马丁", "description": "维斯特洛大陆上的权力斗争与龙的传说。", "price": 65.0, "stock": 95, "category": BookCategory.FANTASY},
            {"title": "纳尼亚传奇：狮子、女巫和魔衣橱", "author": "C.S.刘易斯", "description": "孩子们进入神奇的纳尼亚世界。", "price": 35.0, "stock": 110, "category": BookCategory.FANTASY},
            {"title": "霍比特人", "author": "J.R.R.托尔金", "description": "比尔博·巴金斯的意外冒险之旅。", "price": 42.0, "stock": 85, "category": BookCategory.FANTASY},
            {"title": "黑暗塔", "author": "斯蒂芬·金", "description": "枪侠罗兰寻找黑暗塔的史诗旅程。", "price": 48.0, "stock": 75, "category": BookCategory.FANTASY},
            
            # 悬疑类
            {"title": "福尔摩斯探案集", "author": "阿瑟·柯南·道尔", "description": "经典侦探小说，夏洛克·福尔摩斯的推理故事。", "price": 45.0, "stock": 120, "category": BookCategory.MYSTERY},
            {"title": "东方快车谋杀案", "author": "阿加莎·克里斯蒂", "description": "波洛侦探在东方快车上破解的密室杀人案。", "price": 38.0, "stock": 100, "category": BookCategory.MYSTERY},
            {"title": "无人生还", "author": "阿加莎·克里斯蒂", "description": "孤岛上的连环杀人案，悬疑推理经典。", "price": 36.0, "stock": 95, "category": BookCategory.MYSTERY},
            {"title": "白夜行", "author": "东野圭吾", "description": "跨越19年的爱情与罪恶交织的推理小说。", "price": 42.0, "stock": 110, "category": BookCategory.MYSTERY},
            {"title": "嫌疑人X的献身", "author": "东野圭吾", "description": "数学天才为邻居设计完美犯罪的推理故事。", "price": 39.0, "stock": 105, "category": BookCategory.MYSTERY},
            {"title": "解忧杂货店", "author": "东野圭吾", "description": "神奇杂货店连接过去与未来的温暖故事。", "price": 35.0, "stock": 130, "category": BookCategory.MYSTERY},
            
            # 传记类
            {"title": "史蒂夫·乔布斯传", "author": "沃尔特·艾萨克森", "description": "苹果公司创始人乔布斯的官方传记。", "price": 68.0, "stock": 80, "category": BookCategory.BIOGRAPHY},
            {"title": "富兰克林自传", "author": "本杰明·富兰克林", "description": "美国开国元勋富兰克林的人生智慧。", "price": 45.0, "stock": 60, "category": BookCategory.BIOGRAPHY},
            {"title": "居里夫人传", "author": "艾芙·居里", "description": "两次诺贝尔奖得主居里夫人的传奇人生。", "price": 38.0, "stock": 70, "category": BookCategory.BIOGRAPHY},
            {"title": "林肯传", "author": "戴尔·卡耐基", "description": "美国第16任总统林肯的生平传记。", "price": 42.0, "stock": 65, "category": BookCategory.BIOGRAPHY},
            {"title": "甘地自传", "author": "圣雄甘地", "description": "印度独立运动领袖甘地的自传。", "price": 40.0, "stock": 55, "category": BookCategory.BIOGRAPHY},
            {"title": "拿破仑传", "author": "埃米尔·路德维希", "description": "法国皇帝拿破仑的传奇一生。", "price": 48.0, "stock": 75, "category": BookCategory.BIOGRAPHY},
            
            # 历史类
            {"title": "人类简史", "author": "尤瓦尔·赫拉利", "description": "从石器时代到21世纪的人类发展史。", "price": 55.0, "stock": 150, "category": BookCategory.HISTORY},
            {"title": "未来简史", "author": "尤瓦尔·赫拉利", "description": "探讨人工智能时代人类的未来。", "price": 58.0, "stock": 120, "category": BookCategory.HISTORY},
            {"title": "万历十五年", "author": "黄仁宇", "description": "以1587年为切入点分析明朝政治制度。", "price": 42.0, "stock": 90, "category": BookCategory.HISTORY},
            {"title": "史记", "author": "司马迁", "description": "中国第一部纪传体通史，史学经典。", "price": 65.0, "stock": 70, "category": BookCategory.HISTORY},
            {"title": "资治通鉴", "author": "司马光", "description": "中国古代编年体史书的代表作。", "price": 78.0, "stock": 50, "category": BookCategory.HISTORY},
            {"title": "全球通史", "author": "斯塔夫里阿诺斯", "description": "从史前到21世纪的世界历史。", "price": 88.0, "stock": 60, "category": BookCategory.HISTORY},
            
            # 科技类
            {"title": "Python编程：从入门到实践", "author": "埃里克·马瑟斯", "description": "Python编程语言的入门教程。", "price": 89.0, "stock": 200, "category": BookCategory.TECHNOLOGY},
            {"title": "深入理解计算机系统", "author": "兰德尔·布莱恩特", "description": "计算机系统的经典教材。", "price": 128.0, "stock": 80, "category": BookCategory.TECHNOLOGY},
            {"title": "算法导论", "author": "托马斯·科尔曼", "description": "算法设计与分析的权威教材。", "price": 158.0, "stock": 60, "category": BookCategory.TECHNOLOGY},
            {"title": "人工智能：一种现代方法", "author": "斯图尔特·罗素", "description": "人工智能领域的经典教材。", "price": 168.0, "stock": 70, "category": BookCategory.TECHNOLOGY},
            {"title": "机器学习", "author": "周志华", "description": "机器学习的理论基础与实践方法。", "price": 88.0, "stock": 90, "category": BookCategory.TECHNOLOGY},
            {"title": "数据结构与算法分析", "author": "马克·艾伦·韦斯", "description": "数据结构与算法的经典教材。", "price": 98.0, "stock": 85, "category": BookCategory.TECHNOLOGY},
            
            # 哲学类
            {"title": "理想国", "author": "柏拉图", "description": "古希腊哲学家柏拉图的政治哲学代表作。", "price": 45.0, "stock": 80, "category": BookCategory.PHILOSOPHY},
            {"title": "尼各马可伦理学", "author": "亚里士多德", "description": "亚里士多德关于伦理学的经典著作。", "price": 48.0, "stock": 65, "category": BookCategory.PHILOSOPHY},
            {"title": "纯粹理性批判", "author": "伊曼努尔·康德", "description": "康德哲学的代表作，探讨认识论问题。", "price": 68.0, "stock": 50, "category": BookCategory.PHILOSOPHY},
            {"title": "存在与时间", "author": "马丁·海德格尔", "description": "20世纪最重要的哲学著作之一。", "price": 78.0, "stock": 40, "category": BookCategory.PHILOSOPHY},
            {"title": "论语", "author": "孔子", "description": "儒家经典，记录孔子及其弟子言行。", "price": 35.0, "stock": 120, "category": BookCategory.PHILOSOPHY},
            {"title": "道德经", "author": "老子", "description": "道家哲学的根本经典。", "price": 32.0, "stock": 100, "category": BookCategory.PHILOSOPHY},
            {"title": "沉思录", "author": "马可·奥勒留", "description": "古罗马皇帝的哲学思考录。", "price": 38.0, "stock": 90, "category": BookCategory.PHILOSOPHY}
        ]
        
        # 批量创建书籍
        for book_data in books_data:
            book = Book(**book_data)
            db.session.add(book)
        
        try:
            db.session.commit()
            print(f"成功创建了 {len(books_data)} 本书籍，涵盖所有类别：")
            for category in BookCategory:
                count = len([b for b in books_data if b['category'] == category])
                print(f"- {category.value}: {count}本")
        except Exception as e:
            db.session.rollback()
            print(f"创建书籍时出错: {e}")


def create_tables():
    """创建数据库表并初始化用户数据"""
    with app.app_context():
        # 创建所有表
        db.create_all()
        
        # 检查是否已经有用户数据，避免重复创建
        if User.query.count() == 0:
            # 创建管理员用户
            admin_user = User(
                username='admin',
                email='admin@bookstore.com',
                password='admin123',
                admin=True
            )
            
            # 创建普通用户1
            user1 = User(
                username='user1',
                email='user1@example.com',
                password='user123',
                admin=False
            )
            
            # 创建普通用户2
            user2 = User(
                username='user2',
                email='user2@example.com',
                password='user123',
                admin=False
            )
            
            # 添加到数据库
            db.session.add(admin_user)
            db.session.add(user1)
            db.session.add(user2)
            
            try:
                db.session.commit()
                print("数据库表创建成功，初始用户已添加：")
                print("- 管理员: admin / admin123")
                print("- 用户1: user1 / user123")
                print("- 用户2: user2 / user123")
            except Exception as e:
                db.session.rollback()
                print(f"创建用户时出错: {e}")
        else:
            print("数据库表已存在，跳过用户初始化")
        
        # 创建书籍数据
        createBooks()


if __name__ == '__main__':
    # 在应用启动前创建表和上传文件夹
    create_tables()

    # 确保上传文件夹存在
    upload_folder = app.config['UPLOAD_FOLDER']
    if not os.path.exists(upload_folder):
        os.makedirs(upload_folder)
    
    app.run(debug=True, host='0.0.0.0', port=5001)
