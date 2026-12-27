"""Gom đơn thuốc theo khách cho Nhà thuốc An Khang: tạo đơn, tra đơn của khách, thuốc mua nhiều nhất, hủy đơn."""


def make_book():
    """Có sẵn. Sổ đơn mẫu: 3 đơn của 2 khách."""
    book = {"orders": {}, "by_phone": {}, "next": 1}
    for phone, items in (("0912345678", "PARA x2, VITC x1"), ("0987654321", "AMOX x1"), ("0912345678", "VITC x3")):
        add_order(book, phone, items)
    return book


def _normalize_phone(phone_text):
    """Chuẩn hóa số điện thoại (bỏ khoảng trắng); sai quy tắc báo ValueError."""
    phone = "".join(phone_text.split())
    if len(phone) != 10 or not phone.isdigit() or not phone.startswith("0"):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
    return phone


def parse_items(text):
    """List (mã thuốc, số lượng) từ chuỗi kiểu "PARA x2, VITC x1"."""
    if not text.strip():
        raise ValueError(f"Dòng thuốc sai dạng: {text.strip()}")

    items = []
    seen_codes = set()
    for raw_part in text.split(","):
        part = raw_part.strip()
        tokens = part.split()
        if len(tokens) != 2:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")

        code_raw, qty_raw = tokens
        code = code_raw.upper()
        if not (2 <= len(code) <= 8 and code.isascii() and code.isalnum()):
            raise ValueError(f"Dòng thuốc sai dạng: {part}")

        if len(qty_raw) < 2 or qty_raw[0] not in ("x", "X") or not qty_raw[1:].isdigit():
            raise ValueError(f"Dòng thuốc sai dạng: {part}")

        qty = int(qty_raw[1:])
        if not 1 <= qty <= 10:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")

        if code in seen_codes:
            raise ValueError(f"Thuốc lặp trong đơn: {code}")

        seen_codes.add(code)
        items.append((code, qty))
    return items


def add_order(book, phone_text, items_text):
    """Tạo đơn mới; trả mã đơn DTxxxx."""
    phone = _normalize_phone(phone_text)
    items = parse_items(items_text)

    order_id = f"DT{book['next']:04d}"
    book["next"] += 1
    book["orders"][order_id] = (phone, items)
    book["by_phone"].setdefault(phone, []).append(order_id)
    return order_id


def orders_of(book, phone_text):
    """List mã đơn của khách theo thứ tự tạo."""
    phone = _normalize_phone(phone_text)
    order_ids = book["by_phone"].get(phone)
    if not order_ids:
        raise ValueError(f"Khách {phone} chưa có đơn")
    return order_ids[:]


def top_medicine(book, phone_text):
    """(mã thuốc, tổng số lượng) khách mua nhiều nhất; bằng nhau thì thuốc xuất hiện trước."""
    order_ids = orders_of(book, phone_text)
    totals = {}
    for order_id in order_ids:
        _, items = book["orders"][order_id]
        for code, qty in items:
            totals[code] = totals.get(code, 0) + qty

    best_code = None
    best_qty = -1
    for code, qty in totals.items():
        if qty > best_qty:
            best_code, best_qty = code, qty
    return (best_code, best_qty)


def cancel_order(book, order_text):
    """Hủy đơn; trả số điện thoại của đơn."""
    order_id = order_text.strip().upper()
    order = book["orders"].pop(order_id, None)
    if order is None:
        raise ValueError(f"Không có đơn {order_id}")

    phone, _ = order
    phone_orders = book["by_phone"][phone]
    phone_orders.remove(order_id)
    if not phone_orders:
        del book["by_phone"][phone]
    return phone
