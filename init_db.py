import os, json
from pathlib import Path

def init():
    for d in ["static", "static/images", "templates"]:
        Path(d).mkdir(parents=True, exist_ok=True)
    
    # 初始商品
    if not Path("products.json").exists():
        with open("products.json", "w", encoding="utf-8") as f:
            json.dump([{"id": 1, "name": "Python进阶教程", "price": 19.9, "stock": 10, "download_url": "https://example.com/file1", "description": "高质量PDF教程，含源码。"}], f, indent=4, ensure_ascii=False)
    
    # 初始密码
    if not Path("passwords.json").exists():
        with open("passwords.json", "w", encoding="utf-8") as f:
            json.dump({"1": "PASS_888999"}, f, indent=4)

    # 初始订单
    if not Path("orders.json").exists():
        with open("orders.json", "w", encoding="utf-8") as f:
            json.dump([], f)

    print("✅ 项目初始化完成！")

if __name__ == "__main__":
    init()
