# Mini Shop - 虚拟资源电商系统

一个基于 FastAPI 开发的轻量级虚拟资源电商系统，支持线下支付确认和后台订单管理。

## ✨ 特性

- 🛒 **商品管理** - 支持多商品展示，库存自动管理
- 💰 **支付流程** - 线下支付 + 后台确认机制
- 🔐 **权限控制** - 管理员后台，安全的认证系统
- 📱 **响应式设计** - 移动端友好的 UI（TailwindCSS + Alpine.js）
- 🔄 **实时轮询** - 前端自动检测支付状态
- 📊 **订单管理** - 完整的订单列表和筛选功能
- 🎯 **API 接口** - RESTful API，支持自动化扩展

## 📋 目录

- [快速开始](#快速开始)
- [系统架构](#系统架构)
- [功能说明](#功能说明)
- [业务流程](#业务流程)
- [API 文档](#api-文档)
- [后台管理](#后台管理)
- [部署指南](#部署指南)
- [常见问题](#常见问题)

---

## 🚀 快速开始

### 环境要求

- Python 3.7+
- pip

### 安装步骤

1. **克隆项目**
```bash
cd mini_shop
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **初始化数据**
```bash
python init_db.py
```

这会创建以下文件：
- `products.json` - 商品数据
- `passwords.json` - 提取密码映射
- `orders.json` - 订单记录

4. **启动服务器**
```bash
python -m uvicorn main:app --reload --port 8000
```

5. **访问系统**
- 前台首页：http://localhost:8000
- 后台管理：http://localhost:8000/admin/login
- 默认密码：`admin123`

### 测试账号

**管理员**：
- 地址：http://localhost:8000/admin/login
- 密码：`admin123`

---

## 🏗️ 系统架构

### 项目结构

```
mini_shop/
├── main.py                      # FastAPI 主应用
├── init_db.py                   # 数据库初始化脚本
├── requirements.txt             # Python 依赖
│
├── products.json                # 商品数据
├── orders.json                  # 订单记录
├── passwords.json               # 提取密码映射
│
├── templates/                   # HTML 模板
│   ├── index.html               # 商品列表页
│   ├── pay.html                 # 支付页面
│   ├── orders.html              # 订单列表页
│   ├── admin_login.html         # 后台登录页
│   ├── admin_orders.html        # 后台订单管理
│   └── success.html             # 支付成功页（已弃用）
│
└── static/                      # 静态资源
    └── images/                  # 图片资源
```

### 技术栈

| 层次 | 技术 | 说明 |
|------|------|------|
| **后端** | FastAPI | 现代化的 Python Web 框架 |
| **前端** | HTML + Jinja2 | 服务端渲染 |
| **样式** | TailwindCSS | 实用优先的 CSS 框架 |
| **交互** | Alpine.js | 轻量级前端框架 |
| **数据存储** | JSON 文件 | 简单的文件存储（适合小规模） |
| **认证** | Cookie + SHA256 | 基于哈希的会话管理 |
| **服务器** | Uvicorn | ASGI 服务器 |

### 数据模型

#### 商品（Product）
```json
{
  "id": 1,
  "name": "极客资源包 01",
  "price": 19.9,
  "stock": 100,
  "description": "精选编程资源",
  "download_url": "https://pan.baidu.com/s/123",
  "image": "https://example.com/image.jpg"
}
```

#### 订单（Order）
```json
{
  "order_id": "ORD-ABC123",
  "user_id": "uuid",
  "product_id": 1,
  "status": "pending",           // pending | paid
  "phone": "13800138000",
  "product_name": "极客资源包 01",
  "price": 19.9,
  "pickup_code": "ZipPass_123",
  "download_url": "https://...",
  "time": "2026-01-06 12:00:00"
}
```

---

## 💡 功能说明

### 用户端功能

#### 1. 商品浏览
- 查看所有可用商品
- 实时库存显示
- 商品详情展示

#### 2. 下单购买
- 点击"我想要"创建订单
- 自动生成唯一订单号
- 跳转到支付页面

#### 3. 支付流程
- 扫描二维码/查看支付信息
- 输入手机号作为支付凭证
- 前端自动轮询支付状态
- 支付确认后自动跳转

#### 4. 订单管理
- 查看所有历史订单
- 通过手机号/订单号搜索
- 显示提取密码和下载链接

### 管理员功能

#### 1. 订单列表
- 查看所有订单
- 按状态筛选（全部/待支付/已支付）
- 实时统计数据

#### 2. 支付确认
- 一键确认线下支付
- 自动补充订单信息
- 自动发放资源
- 自动扣减库存

#### 3. 数据统计
- 总订单数
- 待支付数量
- 已支付数量

---

## 🔄 业务流程

### 完整购买流程

```mermaid
graph TD
    A[用户浏览商品] --> B[点击'我想要']
    B --> C[创建 pending 订单]
    C --> D[跳转到支付页面]
    D --> E[用户输入手机号]
    E --> F[提交支付信息]
    F --> G[前端开始轮询]
    G --> H{管理员确认?}
    H -->|否| G
    H -->|是| I[更新订单状态为 paid]
    I --> J[发放提取密码]
    I --> K[扣减库存]
    J --> L[前端检测到状态变化]
    K --> L
    L --> M[自动跳转到订单页]
    M --> N[用户查看资源]
```

### 订单状态流转

| 状态 | 说明 | 触发条件 |
|------|------|----------|
| `pending` | 待支付 | 用户创建订单时 |
| `paid` | 已支付 | 管理员确认支付后 |

### 库存管理

- **创建订单**：不扣库存
- **用户提交手机号**：不扣库存
- **管理员确认支付**：扣减库存

这确保了：
- ✅ 只有真正支付的用户才占用库存
- ✅ 避免恶意下单占用资源
- ✅ 未支付订单不影响库存

---

## 📡 API 文档

### 公开接口

#### 获取首页
```
GET /
```
返回商品列表页面

#### 获取二维码
```
GET /api/qrcode?data=xxx
```
返回二维码图片

#### 检查支付状态
```
GET /api/check_payment/{order_id}
```

**响应**：
```json
{
  "status": "pending"  // pending | paid | not_found
}
```

#### 提交支付信息
```
POST /api/sim_verify/{order_id}
```

**参数**：
- `phone`: 用户手机号（Form）

**响应**：
```json
{
  "success": true,
  "msg": "已提交支付信息，请等待管理员确认",
  "order_id": "ORD-XXX",
  "require_admin_confirm": true
}
```

#### 查询订单
```
GET /orders
```
返回当前用户的订单列表

#### 搜索订单
```
POST /orders/search
```

**参数**：
- `query`: 手机号或订单号（Form）

### 后台管理接口

#### 后台登录
```
POST /admin/login
```

**参数**：
- `password`: 管理员密码（Form）

**响应**：设置 Cookie 并重定向

#### 获取订单列表（页面）
```
GET /admin/orders?status=pending
```

**参数**：
- `status`: 订单状态筛选（可选）

#### 获取订单列表（API）
```
GET /admin/api/orders?status=pending
```

**响应**：
```json
{
  "success": true,
  "orders": [...]
}
```

#### 确认支付
```
POST /admin/api/confirm/{order_id}
```

**参数**：
- `phone`: 用户手机号（可选，Form）

**响应**：
```json
{
  "success": true,
  "msg": "支付确认成功",
  "order": {...},
  "remaining_stock": 99
}
```

#### 获取统计数据
```
GET /admin/api/stats
```

**响应**：
```json
{
  "success": true,
  "stats": {
    "total": 100,
    "pending": 5,
    "paid": 95
  }
}
```

### API 认证

所有后台 API 需要提供管理员 token（Cookie）：

```bash
curl -b "admin_token=TOKEN_HASH" \
  http://localhost:8000/admin/api/orders
```

---

## 🔧 后台管理

### 登录后台

1. 访问 http://localhost:8000/admin/login
2. 输入密码：`admin123`
3. 登录成功后跳转到订单管理页面

### 修改管理员密码

编辑 [main.py:14](main.py#L14)：

```python
ADMIN_PASSWORD = "your_secure_password"
```

或在生产环境使用环境变量：

```python
import os
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
```

### 订单管理

#### 确认支付步骤

1. 在订单列表中找到"待支付"订单
2. 点击右侧"确认支付"按钮
3. 在弹窗中确认用户手机号
4. 点击"确认已支付"
5. 系统自动：
   - 更新订单状态
   - 发放提取密码
   - 扣减库存

#### 筛选订单

- **全部订单**：显示所有订单
- **待支付**：仅显示 pending 状态
- **已支付**：仅显示 paid 状态

---

## 🚀 部署指南

### 开发环境

```bash
# 启动开发服务器（自动重载）
python -m uvicorn main:app --reload --port 8000
```

### 生产环境

#### 使用 Gunicorn + Uvicorn

1. **安装 Gunicorn**
```bash
pip install gunicorn
```

2. **启动服务**
```bash
gunicorn main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile -
```

#### 使用 Docker

创建 `Dockerfile`：

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["gunicorn", "main:app", "--worker-class", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

构建并运行：

```bash
docker build -t mini-shop .
docker run -p 8000:8000 -v $(pwd)/data:/app/data mini-shop
```

#### 使用 Systemd（Linux）

创建服务文件 `/etc/systemd/system/mini-shop.service`：

```ini
[Unit]
Description=Mini Shop API Server
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/var/www/mini-shop
Environment="PATH=/var/www/mini_shop/venv/bin"
ExecStart=/var/www/mini_shop/venv/bin/gunicorn \
    -w 4 \
    -k uvicorn.workers.UvicornWorker \
    -b 0.0.0.0:8000 \
    main:app
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl start mini-shop
sudo systemctl enable mini-shop
```

### Nginx 反向代理

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /var/www/mini-shop/static;
    }
}
```

---

## ❓ 常见问题

### 1. 如何修改默认密码？

编辑 [main.py:14](main.py#L14)：
```python
ADMIN_PASSWORD = "your_new_password"
```

### 2. 如何备份数据？

直接复制 JSON 文件：
```bash
cp products.json products.json.bak
cp orders.json orders.json.bak
```

### 3. 如何重置订单？

删除或清空 `orders.json`：
```bash
echo "[]" > orders.json
```

### 4. 如何添加商品？

编辑 `products.json`，添加新商品：
```json
{
  "id": 3,
  "name": "新商品",
  "price": 99.0,
  "stock": 50,
  "description": "商品描述",
  "download_url": "https://...",
  "image": "https://..."
}
```

### 5. 如何设置提取密码？

编辑 `passwords.json`：
```json
{
  "1": "Password_For_Product_1",
  "2": "Password_For_Product_2"
}
```

### 6. 数据存储在哪里？

- 商品数据：`products.json`
- 订单记录：`orders.json`
- 提取密码：`passwords.json`

### 7. 如何升级到数据库？

当前使用 JSON 文件存储，适合小规模（<1000 订单）。

如需升级到数据库：
1. 安装 SQLAlchemy：`pip install sqlalchemy`
2. 修改 `load_json()` 和 `save_json()` 函数
3. 使用 SQLite/PostgreSQL 替代 JSON 文件

### 8. 如何自动化支付确认？

使用提供的 API 接口：

```bash
#!/bin/bash
# 自动确认所有待支付订单
ADMIN_TOKEN="your_token_hash"

# 获取待支付订单
ORDERS=$(curl -s -b "admin_token=$ADMIN_TOKEN" \
  http://localhost:8000/admin/api/orders?status=pending)

# 确认每个订单
echo "$ORDERS" | jq -r '.orders[].order_id' | while read order_id; do
  curl -X POST -s -b "admin_token=$ADMIN_TOKEN" \
    -d "phone=auto_filled" \
    http://localhost:8000/admin/api/confirm/$order_id
done
```

### 9. 性能如何优化？

- **数据存储**：升级到 SQLite/PostgreSQL
- **缓存**：添加 Redis 缓存商品信息
- **异步**：使用 Celery 处理订单
- **前端**：轮询改为 WebSocket
- **负载均衡**：使用 Nginx + 多个 Uvicorn worker

### 10. 安全性如何加强？

- 使用环境变量存储敏感信息
- 启用 HTTPS（Let's Encrypt）
- 添加 CSRF 保护
- 实现 IP 白名单
- 添加操作日志审计
- 使用数据库替代 JSON 文件
- 添加 rate limiting（速率限制）

---

## 📚 相关文档

- [ADMIN_GUIDE.md](ADMIN_GUIDE.md) - 后台管理详细指南
- [FIX_SUMMARY.md](FIX_SUMMARY.md) - 支付流程修复说明
- [DEPRECATED_CODE.md](DEPRECATED_CODE.md) - 弃用代码说明

---

## 📄 许可证

MIT License

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📮 联系方式 2819699195@qq.com

如有问题或建议，请通过以下方式联系：

- 提交 Issue
- 发送邮件

---

**最后更新**：2026-01-06
**版本**：v1.0.0
