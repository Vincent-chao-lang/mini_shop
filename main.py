import json, uuid, datetime, io, qrcode, base64, hashlib
from pathlib import Path
from fastapi import FastAPI, Request, Response, Form, HTTPException, Cookie, Depends
from fastapi.responses import HTMLResponse, StreamingResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import Optional

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# 简单的后台认证密码（生产环境应使用环境变量或更安全的方式）
ADMIN_PASSWORD = "admin123"
ADMIN_PASSWORD_HASH = hashlib.sha256(ADMIN_PASSWORD.encode()).hexdigest()

PROD_FILE, PASS_FILE, ORDER_FILE = Path("products.json"), Path("passwords.json"), Path("orders.json")

def load_json(path, default=[]):
    try:
        with open(path, "r", encoding="utf-8") as f: return json.load(f)
    except: return default

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f: json.dump(data, f, indent=4, ensure_ascii=False)

# ==================== 后台认证相关 ====================

def verify_admin_token(request: Request) -> bool:
    """验证管理员登录状态"""
    token = request.cookies.get("admin_token")
    return token == ADMIN_PASSWORD_HASH

def require_admin(request: Request):
    """依赖注入：要求管理员权限"""
    if not verify_admin_token(request):
        raise HTTPException(status_code=303, headers={"Location": "/admin/login"})

@app.get("/", response_class=HTMLResponse)
async def index(request: Request, response: Response):
    uid = request.cookies.get("user_id") or str(uuid.uuid4())
    products = load_json(PROD_FILE)
    res = templates.TemplateResponse("index.html", {"request": request, "products": products})
    res.set_cookie(key="user_id", value=uid, max_age=3600*24*30, httponly=True)
    return res

@app.get("/api/qrcode")
async def get_qr(data: str):
    qr = qrcode.make(data)
    buf = io.BytesIO()
    qr.save(buf, format='PNG')
    buf.seek(0)
    return StreamingResponse(buf, media_type="image/png")

# ==================== 旧支付流程（已弃用） ====================
# 保留用于参考，新流程使用 /pay/{pid} + 后台确认
# TODO: 考虑在下个版本删除
#
# 旧流程：用户提交 → 直接扣库存 → 返回 success.html
# 新流程：用户提交 → pending 状态 → 管理员确认 → paid 状态
#
@app.post("/success/{pid}", include_in_schema=False)
async def handle_success(request: Request, response: Response, pid: int, phone: str = Form(...)):
    """
    [已弃用] 旧的支付成功接口

    ⚠️ 此接口已弃用，请勿使用
    新流程请使用：/pay/{pid} → 用户提交手机号 → 管理员后台确认

    保留原因：方便快速回滚和代码参考
    计划删除：v2.0
    """
    import warnings
    warnings.warn(
        "/success/{pid} 接口已弃用，请使用新的支付流程（/pay/{pid} + 后台确认）",
        DeprecationWarning,
        stacklevel=2
    )

    uid = request.cookies.get("user_id")
    products = load_json(PROD_FILE)
    passwords = load_json(PASS_FILE, {})

    # 扣库存
    target = next((p for p in products if p["id"] == pid and p["stock"] > 0), None)
    if not target: return HTMLResponse("库存不足")
    target["stock"] -= 1
    save_json(PROD_FILE, products)

    # 存订单
    order = {
        "user_id": uid, "order_id": f"ORD-{uuid.uuid4().hex[:10].upper()}",
        "phone": phone, "product_name": target["name"], "price": target["price"],
        "pickup_code": passwords.get(str(pid), "N/A"),
        "download_url": target.get("download_url", "#"),
        "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    orders = load_json(ORDER_FILE)
    orders.insert(0, order)
    save_json(ORDER_FILE, orders)
    return templates.TemplateResponse("success.html", {"request": request, "order": order})

@app.get("/orders", response_class=HTMLResponse)
async def history(request: Request):
    uid = request.cookies.get("user_id")
    user_orders = [o for o in load_json(ORDER_FILE) if o.get("user_id") == uid]
    return templates.TemplateResponse("orders.html", {"request": request, "orders": user_orders})

@app.post("/orders/search")
async def search(request: Request, response: Response, query: str = Form(...)):
    all_orders = load_json(ORDER_FILE)
    found = [o for o in all_orders if o.get("phone") == query or o.get("order_id") == query]
    if found:
        response.set_cookie(key="user_id", value=found[0]["user_id"], max_age=3600*24*30)
    return templates.TemplateResponse("orders.html", {"request": request, "orders": found, "query": query})




# --- main.py 新增/修改部分 ---

@app.get("/pay/{pid}", response_class=HTMLResponse)
async def pay_page(request: Request, pid: int):
    products = load_json(PROD_FILE)
    product = next((p for p in products if p["id"] == pid), None)
    if not product or product["stock"] <= 0: return RedirectResponse("/")

    # 1. 进入支付页即预创建订单
    order_id = f"ORD-{uuid.uuid4().hex[:10].upper()}"
    new_pending_order = {
        "user_id": request.cookies.get("user_id"),
        "order_id": order_id,
        "product_id": pid,
        "status": "pending",  # 初始状态
        "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    orders = load_json(ORDER_FILE)
    orders.insert(0, new_pending_order)
    save_json(ORDER_FILE, orders)

    return templates.TemplateResponse("pay.html", {
        "request": request, 
        "product": product, 
        "order_id": order_id
    })

@app.get("/api/check_payment/{order_id}")
async def check_payment(order_id: str):
    """供前端轮询：检查订单是否已支付"""
    orders = load_json(ORDER_FILE)
    order = next((o for o in orders if o["order_id"] == order_id), None)
    if not order: return {"status": "not_found"}
    return {"status": order["status"]}

@app.post("/api/sim_verify/{order_id}")
async def sim_verify(order_id: str, phone: str = Form(...)):
    """
    用户提交支付凭证（手机号）
    注意：这里只记录用户手机号，不改变订单状态，不扣库存
    真正的支付确认需要管理员在后台操作
    """
    orders = load_json(ORDER_FILE)

    order = next((o for o in orders if o["order_id"] == order_id), None)
    if not order:
        return {"success": False, "msg": "订单不存在"}

    # 只记录用户手机号，不改变订单状态
    order["phone"] = phone
    save_json(ORDER_FILE, orders)

    return {
        "success": True,
        "msg": "已提交支付信息，请等待管理员确认",
        "order_id": order_id,
        "require_admin_confirm": True  # 告诉前端需要等待管理员确认
    }


# ==================== 后台管理功能 ====================

@app.get("/admin/login", response_class=HTMLResponse)
async def admin_login(request: Request):
    """后台登录页面"""
    return templates.TemplateResponse("admin_login.html", {"request": request})

@app.post("/admin/login")
async def admin_login_submit(request: Request, password: str = Form(...)):
    """处理后台登录"""
    pwd_hash = hashlib.sha256(password.encode()).hexdigest()

    if pwd_hash == ADMIN_PASSWORD_HASH:
        response = RedirectResponse(url="/admin/orders", status_code=303)
        response.set_cookie(
            key="admin_token",
            value=ADMIN_PASSWORD_HASH,
            max_age=3600*24*7,  # 7天有效期
            httponly=True
        )
        return response
    else:
        return templates.TemplateResponse("admin_login.html", {
            "request": request,
            "error": "密码错误"
        })

@app.post("/admin/logout")
async def admin_logout():
    """后台登出"""
    response = RedirectResponse(url="/admin/login", status_code=303)
    response.delete_cookie("admin_token")
    return response

@app.get("/admin/orders", response_class=HTMLResponse)
async def admin_orders_page(request: Request, status: Optional[str] = None):
    """后台订单列表页面"""
    if not verify_admin_token(request):
        return RedirectResponse(url="/admin/login", status_code=303)

    orders = load_json(ORDER_FILE)
    products = load_json(PROD_FILE)

    # 构建产品ID到名称的映射
    product_map = {p["id"]: p["name"] for p in products}

    # 为每个订单补充产品名称
    for order in orders:
        if "product_name" not in order and "product_id" in order:
            order["product_name"] = product_map.get(order["product_id"], "未知商品")

    # 按状态筛选
    if status:
        orders = [o for o in orders if o.get("status") == status]

    # 按时间倒序排序
    orders.sort(key=lambda x: x.get("time", ""), reverse=True)

    # 统计数据
    stats = {
        "total": len(load_json(ORDER_FILE)),
        "pending": len([o for o in load_json(ORDER_FILE) if o.get("status") == "pending"]),
        "paid": len([o for o in load_json(ORDER_FILE) if o.get("status") == "paid"])
    }

    return templates.TemplateResponse("admin_orders.html", {
        "request": request,
        "orders": orders,
        "stats": stats,
        "current_filter": status or "all"
    })

@app.get("/admin/api/orders")
async def admin_get_orders(request: Request, status: Optional[str] = None):
    """获取订单列表 API（用于自动化）"""
    if not verify_admin_token(request):
        raise HTTPException(status_code=401, detail="未授权")

    orders = load_json(ORDER_FILE)
    products = load_json(PROD_FILE)
    product_map = {p["id"]: p["name"] for p in products}

    for order in orders:
        if "product_name" not in order and "product_id" in order:
            order["product_name"] = product_map.get(order["product_id"], "未知商品")

    if status:
        orders = [o for o in orders if o.get("status") == status]

    orders.sort(key=lambda x: x.get("time", ""), reverse=True)

    return {"success": True, "orders": orders}

@app.post("/admin/api/confirm/{order_id}")
async def admin_confirm_payment(request: Request, order_id: str, phone: Optional[str] = Form(None)):
    """
    确认支付接口（核心业务逻辑）
    当用户线下支付成功后，管理员调用此接口确认订单并发放资源
    """
    if not verify_admin_token(request):
        raise HTTPException(status_code=401, detail="未授权")

    orders = load_json(ORDER_FILE)
    products = load_json(PROD_FILE)
    passwords = load_json(PASS_FILE, {})

    # 查找订单
    order = next((o for o in orders if o["order_id"] == order_id), None)
    if not order:
        return {"success": False, "msg": "订单不存在"}

    # 检查订单状态
    if order.get("status") == "paid":
        return {"success": False, "msg": "订单已支付，无需重复确认"}

    # 获取商品信息
    product = next((p for p in products if p["id"] == order["product_id"]), None)
    if not product:
        return {"success": False, "msg": "商品不存在"}

    # 检查库存
    if product["stock"] <= 0:
        return {"success": False, "msg": "库存不足"}

    # === 确认支付核心逻辑 ===
    # 1. 更新订单状态
    order["status"] = "paid"

    # 2. 补充订单信息
    order["phone"] = phone or order.get("phone", "")
    order["product_name"] = product["name"]
    order["price"] = product["price"]
    order["pickup_code"] = passwords.get(str(product["id"]), "N/A")
    order["download_url"] = product.get("download_url", "#")

    # 3. 扣减库存
    product["stock"] -= 1

    # 4. 保存数据
    save_json(ORDER_FILE, orders)
    save_json(PROD_FILE, products)

    return {
        "success": True,
        "msg": "支付确认成功",
        "order": order,
        "remaining_stock": product["stock"]
    }

@app.get("/admin/api/stats")
async def admin_get_stats(request: Request):
    """获取统计数据 API"""
    if not verify_admin_token(request):
        raise HTTPException(status_code=401, detail="未授权")

    orders = load_json(ORDER_FILE)
    stats = {
        "total": len(orders),
        "pending": len([o for o in orders if o.get("status") == "pending"]),
        "paid": len([o for o in orders if o.get("status") == "paid"])
    }
    return {"success": True, "stats": stats}

