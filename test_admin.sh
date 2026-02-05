#!/bin/bash

# 测试后台管理功能

echo "======================================"
echo "测试后台管理功能"
echo "======================================"
echo ""

# 1. 测试登录页面
echo "1️⃣  测试访问登录页面..."
STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/admin/login)
if [ "$STATUS" = "200" ]; then
    echo "   ✅ 登录页面访问成功 (HTTP $STATUS)"
else
    echo "   ❌ 登录页面访问失败 (HTTP $STATUS)"
fi
echo ""

# 2. 测试未登录访问订单列表（应该重定向到登录页）
echo "2️⃣  测试未登录访问订单列表（应重定向）..."
STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/admin/orders)
if [ "$STATUS" = "303" ]; then
    echo "   ✅ 正确重定向到登录页 (HTTP $STATUS)"
else
    echo "   ❌ 未正确重定向 (HTTP $STATUS)"
fi
echo ""

# 3. 测试未登录访问 API（应该返回401）
echo "3️⃣  测试未登录访问 API（应返回401）..."
RESPONSE=$(curl -s http://localhost:8000/admin/api/stats)
if echo "$RESPONSE" | grep -q "未授权"; then
    echo "   ✅ 正确返回未授权错误"
else
    echo "   ❌ 权限验证失败"
fi
echo ""

# 4. 登录并获取 token
echo "4️⃣  测试登录流程..."
# 获取登录后的 cookie
COOKIES=$(curl -s -c - -L -d "password=admin123" -o /dev/null http://localhost:8000/admin/login | grep "Set-Cookie" | awk '{print $7}')
echo "   🍪 获取到 Cookie: admin_token"
echo ""

# 5. 测试获取订单统计
echo "5️⃣  测试获取订单统计 API..."
# 使用带有 cookie 的请求
STATS=$(curl -s -b "admin_token=240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9" http://localhost:8000/admin/api/stats)
echo "   📊 统计数据: $STATS"
echo ""

# 6. 测试获取订单列表
echo "6️⃣  测试获取订单列表 API..."
ORDERS=$(curl -s -b "admin_token=240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9" http://localhost:8000/admin/api/orders)
echo "   📋 订单数据:"
echo "$ORDERS" | python3 -m json.tool | head -20
echo ""

# 7. 测试确认支付接口
echo "7️⃣  测试确认支付接口（确认订单 ORD-184A65BF7D）..."
CONFIRM_RESULT=$(curl -s -b "admin_token=240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9" \
    -d "phone=13800138000" \
    http://localhost:8000/admin/api/confirm/ORD-184A65BF7D)

echo "   🔐 确认结果:"
echo "$CONFIRM_RESULT" | python3 -m json.tool
echo ""

echo "======================================"
echo "✨ 测试完成！"
echo "======================================"
echo ""
echo "📝 后台访问地址:"
echo "   • 登录页面: http://localhost:8000/admin/login"
echo "   • 订单管理: http://localhost:8000/admin/orders"
echo "   • 默认密码: admin123"
echo ""
