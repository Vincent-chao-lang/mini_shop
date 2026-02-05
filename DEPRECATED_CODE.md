# 项目结构说明

## 📁 核心文件

| 文件 | 说明 | 状态 |
|------|------|------|
| [main.py](main.py) | FastAPI 主应用 | ✅ 使用中 |
| [init_db.py](init_db.py) | 数据库初始化脚本 | ✅ 使用中 |
| [products.json](products.json) | 商品数据 | ✅ 使用中 |
| [orders.json](orders.json) | 订单数据 | ✅ 使用中 |
| [passwords.json](passwords.json) | 提取密码映射 | ✅ 使用中 |
| [requirements.txt](requirements.txt) | Python 依赖 | ✅ 使用中 |

## 🎨 前端模板

| 文件 | 说明 | 状态 |
|------|------|------|
| [templates/index.html](templates/index.html) | 商品列表页 | ✅ 使用中 |
| [templates/pay.html](templates/pay.html) | 支付页面（新流程） | ✅ 使用中 |
| [templates/orders.html](templates/orders.html) | 订单列表页 | ✅ 使用中 |
| [templates/admin_login.html](templates/admin_login.html) | 后台登录页 | ✅ 使用中 |
| [templates/admin_orders.html](templates/admin_orders.html) | 后台订单管理 | ✅ 使用中 |
| [templates/success.html](templates/success.html) | 支付成功页（旧） | ⚠️ **已弃用** |

## ⚠️ 已弃用的代码

### 1. 旧支付流程

**弃用接口**：`POST /success/{pid}` （[main.py:62](main.py#L62-L101)）
- **旧流程**：用户提交 → 直接扣库存 → 返回 `success.html`
- **新流程**：用户提交 → pending 状态 → 管理员确认 → paid 状态
- **保留原因**：方便快速回滚和代码参考
- **计划删除**：v2.0

**弃用模板**：`templates/success.html`
- **旧用途**：支付成功后显示提取密码
- **新方式**：直接跳转到 `/orders` 订单列表页查看
- **保留原因**：UI 设计参考
- **计划删除**：v2.0

### 2. 为什么弃用？

旧流程的问题：
1. ❌ 用户提交后立即扣库存（未确认支付）
2. ❌ 自动发放提取密码（绕过审核）
3. ❌ 无管理员确认环节
4. ❌ 容易被滥用

新流程的优势：
1. ✅ 用户提交后只记录信息（不扣库存）
2. ✅ 管理员确认后才发放资源
3. ✅ 完整的支付审核流程
4. ✅ 库存只在真正支付时扣减

### 3. 如何使用旧代码？

如果需要临时回滚到旧流程：

1. **恢复前端表单提交**：
   ```html
   <!-- 在 index.html 中修改表单 -->
   <form action="/success/{{ product.id }}" method="POST">
       <input name="phone" required>
   </form>
   ```

2. **移除弃用标记**（可选）：
   ```python
   # 在 main.py 中移除 include_in_schema=False
   @app.post("/success/{pid}")  # 移除 include_in_schema=False
   async def handle_success(...):
       # 移除 warnings.warn()
   ```

### 4. API 文档

#### 旧接口（已弃用）

```
POST /success/{pid}
```

**参数**：
- `pid`: 商品 ID
- `phone`: 用户手机号（Form 表单）

**功能**：
1. 扣减商品库存
2. 创建 paid 订单
3. 返回成功页面（含提取密码）

**弃用原因**：
- 绕过了管理员确认环节
- 可能被恶意利用

#### 新接口（推荐使用）

```
GET  /pay/{pid}                    → 创建 pending 订单
POST /api/sim_verify/{order_id}    → 用户提交手机号
POST /admin/api/confirm/{order_id} → 管理员确认支付
GET  /orders                       → 查看订单列表
```

详见 [ADMIN_GUIDE.md](ADMIN_GUIDE.md)

## 🔄 迁移指南

### 从旧流程迁移到新流程

**步骤 1：更新前端表单**
```html
<!-- 旧代码 -->
<form action="/success/{{ product.id }}" method="POST">
    <input name="phone" required>
    <button>立即购买</button>
</form>

<!-- 新代码 -->
<a href="/pay/{{ product.id }}">
    <button>我想要</button>
</a>
```

**步骤 2：调整用户引导文案**
- 旧："提交后立即获得资源"
- 新："提交后等待管理员确认"

**步骤 3：更新后台工作流程**
- 旧：自动处理，无需人工干预
- 新：定期登录后台确认支付

## 📊 流程对比图

### 旧流程（已弃用）
```
用户点击购买 → 提交手机号
    ↓
直接扣库存 ✅
创建订单 ✅
状态：paid ✅
返回 success.html（含密码）✅
    ↓
用户获得资源 ❌（绕过审核）
```

### 新流程（当前使用）
```
用户点击购买 → 创建 pending 订单
    ↓
用户在支付页提交手机号
    ↓
前端轮询等待 ⏳
    ↓
管理员后台确认
    ↓
扣库存 ✅
更新状态：pending → paid ✅
发放密码和链接 ✅
    ↓
前端检测到 paid 状态
自动跳转到订单页 ✅
    ↓
用户查看资源 ✅（经过审核）
```

## 🎯 总结

- ✅ 旧代码已保留并标记为 `@deprecated`
- ✅ 新流程更安全、更可控
- ✅ 如需回滚，参考上面的迁移指南
- ✅ 计划在 v2.0 完全移除旧代码

---

**相关文档**：
- [ADMIN_GUIDE.md](ADMIN_GUIDE.md) - 后台管理使用指南
- [FIX_SUMMARY.md](FIX_SUMMARY.md) - 支付流程修复说明
