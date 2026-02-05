#!/bin/bash

echo "======================================"
echo "测试修复后的支付流程"
echo "======================================"
echo ""

ADMIN_TOKEN="240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9"

# 1. 查看当前订单统计
echo "1️⃣  当前订单统计："
curl -s -b "admin_token=$ADMIN_TOKEN" http://localhost:8000/admin/api/stats | jq '.'
echo ""

# 2. 获取待支付订单
echo "2️⃣  待支付订单列表："
PENDING_ORDERS=$(curl -s -b "admin_token=$ADMIN_TOKEN" http://localhost:8000/admin/api/orders?status=pending)
echo "$PENDING_ORDERS" | jq '.orders[] | {order_id, product_name, status, phone}' | head -20
echo ""

# 提取第一个待支付订单
ORDER_ID=$(echo "$PENDING_ORDERS" | jq -r '.orders[0].order_id')
echo "📝 将测试订单: $ORDER_ID"
echo ""

# 3. 测试用户提交支付信息（不改变状态）
echo "3️⃣  用户提交支付信息（模拟前端调用）："
SUBMIT_RESULT=$(curl -s -X POST \
  -d "phone=13900000000" \
  http://localhost:8000/api/sim_verify/$ORDER_ID)

echo "$SUBMIT_RESULT" | jq '.'
echo ""

# 4. 检查订单状态（应该是 pending）
echo "4️⃣  检查订单状态（应该仍是 pending）："
STATUS=$(curl -s http://localhost:8000/api/check_payment/$ORDER_ID)
echo "$STATUS" | jq '.'
echo ""

# 5. 管理员确认支付
echo "5️⃣  管理员确认支付："
CONFIRM_RESULT=$(curl -s -X POST \
  -b "admin_token=$ADMIN_TOKEN" \
  -d "phone=13900000000" \
  http://localhost:8000/admin/api/confirm/$ORDER_ID)

echo "$CONFIRM_RESULT" | jq '.'
echo ""

# 6. 再次检查订单状态（应该是 paid）
echo "6️⃣  再次检查订单状态（应该是 paid）："
STATUS=$(curl -s http://localhost:8000/api/check_payment/$ORDER_ID)
echo "$STATUS" | jq '.'
echo ""

# 7. 查看订单详情
echo "7️⃣  查看完整订单详情："
ORDERS=$(curl -s -b "admin_token=$ADMIN_TOKEN" http://localhost:8000/admin/api/orders)
echo "$ORDERS" | jq ".orders[] | select(.order_id == \"$ORDER_ID\")"
echo ""

echo "======================================"
echo "✨ 测试完成！"
echo "======================================"
echo ""
echo "✅ 正确流程："
echo "   1. 用户创建订单 → pending"
echo "   2. 用户提交手机号 → 仍为 pending（仅记录信息）"
echo "   3. 管理员后台确认 → 变为 paid + 发放资源 + 扣库存"
echo "   4. 前端轮询检测到 paid → 自动跳转"
echo ""
