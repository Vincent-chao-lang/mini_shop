# 📚 文档中心

Mini Shop 虚拟资源电商系统的完整文档索引。

---

## 🚀 快速入门

### 新手必读
1. **[README.md](README.md)** - 项目完整文档
   - 项目介绍和特性
   - 系统架构说明
   - 业务流程详解
   - API 文档
   - 部署指南
   - 常见问题

2. **[QUICKSTART.md](QUICKSTART.md)** - 5 分钟快速开始
   - 安装步骤
   - 用户流程
   - 管理员流程
   - 核心功能速查
   - 常见问题

### 推荐阅读顺序
```
第一步：QUICKSTART.md     → 快速上手
第二步：README.md         → 深入了解
第三步：ADMIN_GUIDE.md    → 后台管理
第四步：ROADMAP.md        → 未来规划
```

---

## 📖 功能文档

### 用户功能
- **商品浏览**
  - 商品列表展示
  - 库存实时显示
  - 商品详情查看

- **下单购买**
  - 创建订单流程
  - 支付页面说明
  - 手机号提交

- **订单管理**
  - 查看历史订单
  - 搜索订单（手机号/订单号）
  - 获取提取密码和下载链接

### 管理员功能
详见：**[ADMIN_GUIDE.md](ADMIN_GUIDE.md)**

- **登录认证**
  - 后台登录
  - 密码管理
  - 会话保持

- **订单管理**
  - 订单列表查看
  - 状态筛选（全部/待支付/已支付）
  - 确认支付操作
  - 订单详情查看

- **数据统计**
  - 订单总数
  - 待支付数量
  - 已支付数量

- **API 接口**
  - 获取订单列表
  - 确认支付接口
  - 统计数据接口

---

## 🔧 技术文档

### 系统架构
- **技术栈**
  - 后端：FastAPI
  - 前端：HTML + Jinja2 + TailwindCSS + Alpine.js
  - 存储：JSON 文件
  - 服务器：Uvicorn

- **数据模型**
  - 商品（Product）
  - 订单（Order）
  - 密码（Password）

- **目录结构**
  ```
  mini_shop/
  ├── main.py              # 主应用
  ├── init_db.py           # 初始化脚本
  ├── templates/           # 模板文件
  ├── products.json        # 商品数据
  ├── orders.json          # 订单数据
  └── passwords.json       # 密码数据
  ```

### API 文档
详见：**[README.md#api-文档](README.md#api-文档)**

- 公开接口
  - `GET /` - 首页
  - `GET /api/qrcode` - 二维码
  - `POST /api/sim_verify` - 提交支付信息
  - `GET /orders` - 订单列表

- 后台接口
  - `POST /admin/login` - 登录
  - `GET /admin/orders` - 订单管理
  - `POST /admin/api/confirm` - 确认支付
  - `GET /admin/api/stats` - 统计数据

---

## 🛠️ 开发文档

### 开发环境搭建
```bash
# 1. 克隆项目
git clone <repo_url>
cd mini_shop

# 2. 安装依赖
pip install -r requirements.txt

# 3. 初始化数据
python init_db.py

# 4. 启动开发服务器
python -m uvicorn main:app --reload --port 8000
```

### 代码规范
- **Python**：遵循 PEP 8
- **JavaScript**：使用现代 ES6+ 语法
- **HTML**：语义化标签
- **CSS**：TailwindCSS 实用类

### 测试
详见：**[test_admin.sh](test_admin.sh)** 和 **[test_payment_flow.sh](test_payment_flow.sh)**

- 后台功能测试
- 支付流程测试
- API 接口测试

---

## 📋 运维文档

### 部署指南
详见：**[README.md#部署指南](README.md#部署指南)**

- **开发环境**
  - 使用 Uvicorn 自动重载

- **生产环境**
  - Gunicorn + Uvicorn
  - Docker 容器化
  - Systemd 服务
  - Nginx 反向代理

### 数据备份
```bash
# 备份所有数据
cp products.json products.json.bak
cp orders.json orders.json.bak
cp passwords.json passwords.json.bak
```

### 数据恢复
```bash
# 恢复数据
cp products.json.bak products.json
cp orders.json.bak orders.json
cp passwords.json.bak passwords.json
```

### 监控和日志
- **访问日志**：Nginx access.log
- **错误日志**：Nginx error.log
- **应用日志**：Uvicorn 输出

---

## 🐛 问题排查

### 常见问题
详见：**[README.md#常见问题](README.md#常见问题)**

1. **服务器启动失败**
   - 检查端口占用
   - 检查依赖安装

2. **订单状态不对**
   - 检查后台确认流程
   - 查看 orders.json

3. **库存不扣减**
   - 确认订单状态为 paid
   - 检查商品库存

4. **无法登录后台**
   - 确认密码正确
   - 清除浏览器 Cookie

### 调试技巧
```bash
# 查看订单数据
cat orders.json | python -m json.tool

# 查看商品库存
cat products.json | python -m json.tool

# 测试 API 接口
curl http://localhost:8000/admin/api/stats
```

---

## 📝 更新日志

### v1.0.0 (2026-01-06)
- ✅ 初始版本发布
- ✅ 商品展示功能
- ✅ 订单管理系统
- ✅ 后台确认支付
- ✅ 完整文档编写

### 即将发布
详见：**[ROADMAP.md](ROADMAP.md)**

---

## 🔗 相关资源

### 官方文档
- [FastAPI 官方文档](https://fastapi.tiangolo.com/)
- [TailwindCSS 文档](https://tailwindcss.com/docs)
- [Alpine.js 文档](https://alpinejs.dev/)

### 社区资源
- [GitHub Issues](../../issues)
- [GitHub Discussions](../../discussions)

### 项目文档
- [README.md](README.md) - 完整项目文档
- [QUICKSTART.md](QUICKSTART.md) - 快速开始指南
- [ADMIN_GUIDE.md](ADMIN_GUIDE.md) - 后台管理指南
- [FIX_SUMMARY.md](FIX_SUMMARY.md) - 支付流程修复说明
- [DEPRECATED_CODE.md](DEPRECATED_CODE.md) - 弃用代码说明
- [ROADMAP.md](ROADMAP.md) - 项目路线图

---

## 💡 贡献指南

### 如何贡献
1. Fork 项目
2. 创建功能分支
3. 提交代码
4. 发起 Pull Request

详见：**[ROADMAP.md#贡献指南](ROADMAP.md#贡献指南)**

### 报告问题
- 使用 GitHub Issues
- 提供详细的复现步骤
- 附上错误日志

---

## 📞 获取帮助

### 文档搜索
使用 `Ctrl+F` 或 `Cmd+F` 在文档中搜索关键词。

### 常用搜索关键词
- "安装" - 快速找到安装步骤
- "部署" - 部署相关内容
- "API" - 接口文档
- "后台" - 管理员功能
- "支付" - 支付流程说明

### 获取支持
- 📧 提交 Issue
- 💬 加入讨论
- 📖 查看文档

---

## 📊 文档统计

| 文档 | 字数 | 主题 |
|------|------|------|
| README.md | ~8000 | 完整项目文档 |
| QUICKSTART.md | ~2000 | 快速开始 |
| ADMIN_GUIDE.md | ~3000 | 后台管理 |
| ROADMAP.md | ~4000 | 未来规划 |
| FIX_SUMMARY.md | ~2000 | 修复说明 |
| DEPRECATED_CODE.md | ~1500 | 弃用代码 |
| **总计** | **~20500** | **6 个文档** |

---

## 🎯 文档维护

### 更新频率
- **主要文档**：每个版本更新
- **API 文档**：接口变更时更新
- **FAQ**：问题积累时更新

### 文档版本
- 当前文档版本：v1.0.0
- 最后更新：2026-01-06
- 维护者：Mini Shop Team

---

**文档中心由 Mini Shop Team 维护**
**最后更新：2026-01-06**
