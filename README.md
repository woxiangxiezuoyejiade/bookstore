# 小型书店系统

这是一个使用Flask作为后端，Vue.js作为前端的小型书店系统。系统实现了用户注册登录、图书浏览、购物车管理、订单创建和退款等功能。

## 后端技术栈

- Flask: Web框架
- SQLAlchemy: ORM数据库操作
- SQLite: 轻量级数据库
- JWT: 用户认证
- Flask-CORS: 处理跨域请求

## 功能特性

- 用户管理：注册、登录
- 图书管理：浏览图书列表、查看图书详情
- 购物车：添加商品、更新数量、删除商品
- 订单管理：创建订单、查看订单列表、查看订单详情
- 退款处理：申请退款、恢复库存
- discount

## 安装与运行

### 后端

1. 安装依赖：

```bash
pip install -r requirements.txt
```

2. 运行应用：

```bash
python app.py
```

后端服务将在 http://localhost:5000 上运行。

### 前端

1. 进入前端目录：

```bash
cd frontend
```

2. 安装依赖：

```bash
npm install
# 或
pnpm install
```

3. 运行开发服务器：

```bash
npm run dev
# 或
pnpm run dev
```

前端应用将在 http://localhost:5173 上运行。

## API文档

### 用户相关

- `POST /api/register`: 用户注册
- `POST /api/login`: 用户登录

### 图书相关

- `GET /api/books`: 获取所有图书
- `GET /api/books/<book_id>`: 获取单本图书详情

### 购物车相关

- `GET /api/cart`: 获取用户购物车
- `POST /api/cart/add`: 添加商品到购物车
- `PUT /api/cart/update/<item_id>`: 更新购物车商品数量
- `DELETE /api/cart/remove/<item_id>`: 从购物车中删除商品

### 订单相关

- `POST /api/orders`: 创建订单
- `GET /api/orders`: 获取用户订单列表
- `GET /api/orders/<order_id>`: 获取订单详情
- `POST /api/orders/<order_id>/refund`: 申请退款

## 数据库模型

- User: 用户信息
- Book: 图书信息
- CartItem: 购物车项
- Order: 订单信息
- OrderItem: 订单项

## 注意事项

- 本项目使用SQLite作为数据库，数据存储在`bookstore.db`文件中
- 首次运行时会自动创建数据库表并添加示例图书数据
- API认证使用JWT令牌，请在请求头中添加`Authorization: Bearer <token>`