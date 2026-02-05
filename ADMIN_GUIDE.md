# 后台管理系统使用指南

## 🎯 功能概述

已成功实现订单后台管理功能，支持线下支付确认和订单状态管理。

## 📋 实现的功能

### 1. 后台登录认证
- ✅ 简单密码保护（SHA256 哈希）
- ✅ Cookie 会话管理（7天有效期）
- ✅ 自动重定向未登录用户

### 2. 订单列表管理
- ✅ 展示所有订单（支持状态筛选）
- ✅ 实时统计数据（总订单/待支付/已支付）
- ✅ 订单详细信息展示
- ✅ 美观的响应式界面

### 3. 确认支付功能
- ✅ 手动确认订单支付
- ✅ 自动补充订单信息（手机号、商品名、价格等）
- ✅ 自动发放提取密码和下载链接
- ✅ 自动扣减商品库存
- ✅ 防重复确认检查

### 4. API 接口（预留自动化）
- ✅ GET `/admin/api/orders` - 获取订单列表
- ✅ GET `/admin/api/stats` - 获取统计数据
- ✅ POST `/admin/api/confirm/{order_id}` - 确认支付
- ✅ 所有接口均包含权限验证

---

## 🚀 访问地址

| 页面/功能 | URL |
|----------|-----|
| 后台登录 | http://localhost:8000/admin/login |
| 订单管理 | http://localhost:8000/admin/orders |
| 订单列表 API | http://localhost:8000/admin/api/orders |
| 统计数据 API | http://localhost:8000/admin/api/stats |
| 确认支付 API | POST http://localhost:8000/admin/api/confirm/{order_id} |

**默认密码**: `admin123`

⚠️ **生产环境安全建议**：
- 修改 [main.py:14](main.py#L14) 中的 `ADMIN_PASSWORD`
- 或使用环境变量：`os.getenv("ADMIN_PASSWORD", "admin123")`

---

## 📖 使用流程

### 方式一：Web 界面操作

1. **登录后台**
   ```
   访问: http://localhost:8000/admin/login
   输入密码: admin123
   ```

2. **查看订单**
   - 自动显示所有订单
   - 顶部卡片显示统计数据
   - 点击标签筛选：全部/待支付/已支付

3. **确认支付**
   - 找到状态为"待支付"的订单
   - 点击右侧"确认支付"按钮
   - 在弹窗中输入用户手机号
   - 点击"确认已支付"
   - 系统自动：
     * 更新订单状态为"已支付"
     * 发放提取密码和下载链接
     * 扣减商品库存

4. **查看结果**
   - 订单状态变为"已支付"
   - 用户可在前台订单页面查看
   - 库存已自动扣减

### 方式二：API 自动化（脚本调用）

```bash
# 1. 获取待支付订单列表
curl -b "admin_token=YOUR_TOKEN" \
  http://localhost:8000/admin/api/orders?status=pending

# 2. 确认支付
curl -X POST \
  -b "admin_token=YOUR_TOKEN" \
  -d "phone=13800138000" \
  http://localhost:8000/admin/api/confirm/ORD-XXXXXXXX

# 3. 获取统计信息
curl -b "admin_token=YOUR_TOKEN" \
  http://localhost:8000/admin/api/stats
```

**自动化脚本示例**（[test_admin.sh](test_admin.sh)）：

```bash
#!/bin/bash
# 批量确认所有待支付订单
ADMIN_TOKEN="240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9"

# 获取待支付订单
ORDERS=$(curl -s -b "admin_token=$ADMIN_TOKEN" \
  http://localhost:8000/admin/api/orders?status=pending)

# 提取订单号并确认
echo "$ORDERS" | jq -r '.orders[].order_id' | while read order_id; do
  echo "确认订单: $order_id"
  curl -X POST -s -b "admin_token=$ADMIN_TOKEN" \
    -d "phone=13800138000" \
    http://localhost:8000/admin/api/confirm/$order_id | jq -r '.msg'
done
```

---

## 🔄 完整业务流程

### 用户购买流程

```
1. 用户访问前台 → 浏览商品
2. 点击"我想要" → 创建 pending 订单
3. 跳转到支付页面（显示二维码/账号信息）
4. 用户线下转账（微信/支付宝/银行转账）
5. 管理员在后台确认收到款项
6. 管理员在后台点击"确认支付"
7. 用户订单状态变为"已支付"
8. 用户获得提取密码和下载链接
```

### 订单状态转换

```
创建订单 → pending（待支付）
    ↓
管理员确认支付 → paid（已支付）+ 发放资源 + 扣库存
```

---

## 📊 测试结果

所有功能测试通过 ✅：

```
✅ 登录页面访问成功 (HTTP 200)
✅ 未登录访问正确重定向 (HTTP 303)
✅ API 权限验证正确 (HTTP 401)
✅ 统计数据获取成功
✅ 订单列表获取成功
✅ 支付确认功能正常
   - 订单状态更新: pending → paid
   - 自动补充商品信息
   - 自动发放提取密码
   - 自动扣减库存（剩余 98）
```

---

## 🛠️ 技术实现细节

### 认证机制
- 使用 SHA256 哈希存储密码
- Cookie 存储 token（HttpOnly 安全）
- 7天自动登录有效期

### 核心业务逻辑
见 [main.py:259-313](main.py#L259-L313)：

```python
@app.post("/admin/api/confirm/{order_id}")
async def admin_confirm_payment(...):
    # 1. 验证权限
    # 2. 查找订单
    # 3. 检查状态和库存
    # 4. 更新订单状态
    # 5. 补充订单信息
    # 6. 扣减库存
    # 7. 返回结果
```

### 数据结构
订单状态：
- `pending`: 待支付（刚创建，未确认）
- `paid`: 已支付（管理员确认后）

订单完整字段：
```json
{
  "user_id": "xxx",
  "order_id": "ORD-XXX",
  "product_id": 2,
  "status": "paid",          // 关键字段
  "time": "2026-01-06 10:40:07",
  "phone": "13800138000",    // 确认时填写
  "product_name": "机械键盘", // 确认时补充
  "price": 299.0,            // 确认时补充
  "pickup_code": "xxx",      // 确认时发放
  "download_url": "xxx"      // 确认时发放
}
```

---

## 🚀 后续扩展建议

### 1. 自动化对接
- 对接微信/支付宝支付回调
- 轮询第三方支付接口自动确认
- 钉钉/企业微信通知新订单

### 2. 功能增强
- 订单导出（Excel/CSV）
- 订单搜索和筛选
- 订单详情查看
- 批量确认支付
- 订单备注功能

### 3. 安全加固
- 使用数据库存储管理员账号
- 添加操作日志审计
- IP 白名单限制
- 多因素认证（2FA）

### 4. 用户体验
- 移动端优化
- 实时订单通知
- 数据可视化图表

---

## 📝 修改的文件

| 文件 | 说明 |
|------|------|
| [main.py](main.py) | 新增后台管理路由和 API |
| [templates/admin_login.html](templates/admin_login.html) | 后台登录页面 |
| [templates/admin_orders.html](templates/admin_orders.html) | 订单管理页面 |
| [test_admin.sh](test_admin.sh) | 功能测试脚本 |

---

## 🎉 总结

✅ 已完整实现后台订单管理功能
✅ 支持手动确认线下支付
✅ 预留 API 接口供自动化使用
✅ 所有测试通过
✅ 代码已运行在 http://localhost:8000

现在你可以：
1. 访问 http://localhost:8000/admin/login 登录后台
2. 查看和管理所有订单
3. 确认线下支付并自动发放资源
4. 使用 API 编写自动化脚本
