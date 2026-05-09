# 江溪溪拌粉财务管理系统 - 后端

一个完整的Python Flask后端系统，支持多用户、数据持久化存储。

## 项目结构

```
backend/
├── app.py                  # Flask应用主文件
├── config.py               # 配置文件
├── models.py               # 数据库模型
├── routes.py               # API路由
├── requirements.txt        # Python依赖
├── .env.example            # 环境变量示例
├── Procfile                # 部署配置
├── runtime.txt             # Python版本
└── README.md               # 本文件
```

## 快速开始

### 1. 本地开发环境设置

#### 前置条件
- Python 3.8+
- pip
- Git

#### 安装步骤

```bash
# 1. 克隆或下载项目
cd backend

# 2. 创建虚拟环境
python -m venv venv

# 3. 激活虚拟环境
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 4. 安装依赖
pip install -r requirements.txt

# 5. 复制环境变量文件
cp .env.example .env

# 6. 运行应用
python app.py
```

应用将在 `http://localhost:5000` 运行

### 2. API文档

#### 认证端点

**注册**
```
POST /api/auth/register
Content-Type: application/json

{
  "username": "your_username",
  "email": "your_email@example.com",
  "password": "your_password"
}

响应: 201 Created
{
  "message": "注册成功",
  "user": {
    "id": 1,
    "username": "your_username",
    "email": "your_email@example.com",
    "created_at": "2024-01-01T00:00:00"
  }
}
```

**登录**
```
POST /api/auth/login
Content-Type: application/json

{
  "username": "your_username",
  "password": "your_password"
}

响应: 200 OK
{
  "message": "登录成功",
  "access_token": "eyJhbGc...",
  "user": {...}
}
```

**获取当前用户信息**
```
GET /api/auth/me
Authorization: Bearer {access_token}

响应: 200 OK
{
  "id": 1,
  "username": "your_username",
  "email": "your_email@example.com",
  "created_at": "2024-01-01T00:00:00"
}
```

#### 门店管理端点

**获取所有门店**
```
GET /api/stores
Authorization: Bearer {access_token}
```

**创建门店**
```
POST /api/stores
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "name": "1号门店",
  "location": "朝阳区",
  "rent": 5000,
  "utility": 1000,
  "labor": 8000
}
```

**更新门店**
```
PUT /api/stores/{store_id}
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "name": "1号门店（更新）",
  "rent": 6000
}
```

**删除门店**
```
DELETE /api/stores/{store_id}
Authorization: Bearer {access_token}
```

#### 数据上传端点

**获取菜品数据**
```
GET /api/products?store_id={store_id}
Authorization: Bearer {access_token}
```

**创建单条菜品数据**
```
POST /api/products
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "store_id": 1,
  "period": "2024-01",
  "product_name": "溪州拌粉",
  "quantity": 100,
  "price": 18,
  "unit_cost": 2.5
}
```

**批量创建菜品数据**
```
POST /api/products/batch
Authorization: Bearer {access_token}
Content-Type: application/json

[
  {
    "store_id": 1,
    "period": "2024-01",
    "product_name": "溪州拌粉",
    "quantity": 100,
    "price": 18,
    "unit_cost": 2.5
  },
  {
    "store_id": 1,
    "period": "2024-01",
    "product_name": "香辣拌粉",
    "quantity": 80,
    "price": 20,
    "unit_cost": 2.8
  }
]
```

#### 其他数据端点

类似的端点存在于：
- `/api/revenue` - 收入数据
- `/api/expenses` - 费用数据
- `/api/costs` - 成本汇总数据

每个端点都支持 GET（查询）和 POST（创建），以及 `/batch` 用于批量创建。

## 部署指南

### 选项1：Railway（推荐）

Railway是一个简单的云部署平台，非常适合Python应用。

#### 步骤：

1. **注册Railway账号**
   - 访问 https://railway.app
   - 用GitHub账号登录

2. **部署项目**
   ```bash
   # 安装Railway CLI
   npm install -g @railway/cli
   
   # 登录
   railway login
   
   # 初始化项目
   railway init
   
   # 添加PostgreSQL数据库
   railway add --service postgres
   
   # 部署
   railway up
   ```

3. **配置环境变量**
   - 在Railway Dashboard中设置：
   - `FLASK_ENV=production`
   - `JWT_SECRET_KEY=你的秘钥（生成一个随机字符串）`
   - `DATABASE_URL=<Railway自动提供>`

4. **获取应用URL**
   - Railway会提供一个公开URL，如 `https://your-app.railway.app`

### 选项2：Heroku（现已收费）

如果使用Heroku，需要付费。Railway是更好的免费选择。

### 选项3：自行托管

如果有自己的服务器：

```bash
# 安装依赖
pip install -r requirements.txt

# 使用gunicorn运行
gunicorn "app:create_app()" --bind 0.0.0.0:5000

# 使用Nginx反向代理（可选）
# 配置Nginx指向 http://localhost:5000
```

## 前端集成

前端应该通过以下步骤与后端集成：

1. **登录**
```javascript
const response = await fetch('https://your-backend-url/api/auth/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ username: 'user', password: 'pass' })
});

const data = await response.json();
const token = data.access_token;
localStorage.setItem('auth_token', token);
```

2. **请求数据**
```javascript
const token = localStorage.getItem('auth_token');
const response = await fetch('https://your-backend-url/api/stores', {
  headers: { 'Authorization': `Bearer ${token}` }
});
```

3. **上传数据**
```javascript
await fetch('https://your-backend-url/api/products/batch', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${token}`
  },
  body: JSON.stringify([...products])
});
```

## 数据库架构

### 表结构

- **users**: 用户账户
- **stores**: 门店信息
- **product_data**: 菜品销量数据
- **revenue_data**: 收入数据
- **expense_data**: 费用数据
- **cost_data**: 成本汇总数据

每条数据都关联到特定用户和门店，确保数据隔离和安全。

## 安全性

### 已实现的安全特性

- ✅ 密码使用bcrypt哈希存储
- ✅ JWT令牌认证
- ✅ CORS保护
- ✅ 数据库查询参数化（防止SQL注入）
- ✅ 用户数据隔离

### 生产环境检查清单

- [ ] 更改JWT_SECRET_KEY为强随机字符串
- [ ] 使用HTTPS
- [ ] 启用数据库备份
- [ ] 设置日志和监控
- [ ] 定期更新依赖包
- [ ] 实施速率限制
- [ ] 添加详细的错误日志

## 常见问题

**Q: 如何重置密码？**
A: 目前需要手动操作数据库。生产环境应添加密码重置功能。

**Q: 如何导出数据？**
A: 可以通过API获取所有数据，然后导出为JSON或CSV。

**Q: 如何支持多语言？**
A: 在响应中使用i18n库处理多语言消息。

## 支持

如有问题，请检查：
1. 日志输出
2. 数据库连接
3. 环境变量配置
4. API请求格式

## License

MIT
