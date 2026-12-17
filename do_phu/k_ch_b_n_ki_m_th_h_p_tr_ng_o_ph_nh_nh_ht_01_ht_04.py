# -*- coding: utf-8 -*-
"""
PHẦN B - KIỂM THỬ HỘP TRẮNG & ĐO ĐỘ PHỦ NHÁNH (WHITE-BOX & BRANCH COVERAGE)
Phụ trách: Đỗ Duy Anh (Cụm 4) — Ánh xạ trực tiếp với các mô-đun nghiệp vụ lõi của OpenCart 3.0
(Mô phỏng trung thực logic xử lý PHP của OpenCart sang Python để đo độ phủ câu lệnh & nhánh bằng pytest-cov).

Lệnh chạy xuất báo cáo HTML vào thư mục do_phu/:
    pytest do_phu/kichban_hop_trang_dophu.py --cov=do_phu.kichban_hop_trang_dophu --cov-branch --cov-report=html:do_phu/htmlcov -v
"""
from datetime import date


# ==============================================================================
# 1. CÁC HÀM LOGIC NGHIỆP VỤ CỐT LÕI (ÁNH XẠ TỪ CONTROLLER/LIBRARY OPENCART 3.0)
# ==============================================================================

def ht01_validate_add_to_cart_qty(raw_qty, current_stock):
    """
    HT-01 (Độ phức tạp McCabe V(G) = 4): Kiểm tra tính hợp lệ của Số lượng đặt hàng & Tồn kho.
    - Nhánh 1: Không phải số nguyên hợp lệ -> ValueError
    - Nhánh 2: Số lượng <= 0 -> Từ chối (khắc phục lỗi BUG-01, BUG-02, BUG-03)
    - Nhánh 3: Số lượng > tồn kho -> Cảnh báo gắn cờ '***' (Out of stock warning)
    - Nhánh 4: Hợp lệ trong tồn kho -> Cho phép thêm bình thường
    """
    try:
        qty = int(str(raw_qty).strip())
    except ValueError:
        return {"valid": False, "code": "ERR_NOT_INTEGER", "mark_asterisk": False}

    if qty <= 0:
        return {"valid": False, "code": "ERR_NON_POSITIVE_QTY", "mark_asterisk": False}
    elif qty > current_stock:
        return {"valid": True, "code": "WARN_EXCEEDS_STOCK", "mark_asterisk": True}
    else:
        return {"valid": True, "code": "OK_IN_STOCK", "mark_asterisk": False}


def ht02_validate_register_credentials(telephone, password, confirm_password, agree_policy):
    """
    HT-02 (Độ phức tạp McCabe V(G) = 5): Kiểm tra ràng buộc Đăng ký tài khoản chuẩn hóa.
    Bao phủ các nhánh kiểm tra Privacy Policy, định dạng SĐT thuần số [3..32], biên Mật khẩu [4..20] và khớp Confirm.
    """
    if not agree_policy:
        return {"valid": False, "error": "Warning: You must agree to the Privacy Policy!"}

    clean_phone = str(telephone).strip()
    if not (3 <= len(clean_phone) <= 32) or not clean_phone.isdigit():
        return {"valid": False, "error": "Telephone must be 3-32 digits only!"}

    if not (4 <= len(password) <= 20):
        return {"valid": False, "error": "Password must be between 4 and 20 characters!"}

    if password != confirm_password:
        return {"valid": False, "error": "Password confirmation does not match password!"}

    return {"valid": True, "error": ""}


def ht03_calculate_checkout_order_total(sub_total, flat_shipping_rate, coupon_percent=0, tax_rate=0.0):
    """
    HT-03 (Độ phức tạp McCabe V(G) = 4): Tính tổng tiền thanh toán Step 6 Confirm Order.
    Công thức chuẩn: Total = (Sub-Total - Discount) * (1 + tax_rate) + Flat Shipping Rate.
    """
    if sub_total <= 0:
        raise ValueError("Giỏ hàng trống không thể tính tổng thanh toán!")

    if not (0 <= coupon_percent <= 100):
        raise ValueError("Phần trăm giảm giá Coupon không hợp lệ!")

    discount = round(sub_total * (coupon_percent / 100.0), 2)
    taxable_amount = max(0.0, sub_total - discount)
    tax_amount = round(taxable_amount * tax_rate, 2)
    shipping = flat_shipping_rate if taxable_amount > 0 else 0.0
    final_total = round(taxable_amount + tax_amount + shipping, 2)

    return {
        "sub_total": round(sub_total, 2),
        "discount": discount,
        "tax": tax_amount,
        "shipping": round(shipping, 2),
        "total": final_total,
    }


def ht04_validate_return_request(order_id, product_name, reason_id, order_date_iso, today_iso="2026-12-17"):
    """
    HT-04 (Độ phức tạp McCabe V(G) = 4): Kiểm tra biểu mẫu Đổi trả hàng (Product Returns).
    Bao phủ các nhánh thiếu Order ID / Product Name, thiếu Reason và chặn Ngày đặt hàng tương lai (khắc phục BUG-07).
    """
    if not str(order_id).strip() or not str(product_name).strip():
        return {"valid": False, "error": "Order ID and Product Name required!"}

    if reason_id is None:
        return {"valid": False, "error": "You must select a return product reason!"}

    ordered_dt = date.fromisoformat(order_date_iso)
    current_dt = date.fromisoformat(today_iso)
    if ordered_dt > current_dt:
        return {"valid": False, "error": "Order Date cannot be in the future!"}

    return {"valid": True, "status": "Awaiting Products"}


# ==============================================================================
# 2. BỘ CA KIỂM THỬ ĐƠN VỊ ĐẠT 100% ĐỘ PHỦ CÂU LỆNH & 100% ĐỘ PHỦ NHÁNH (C1/C2)
# ==============================================================================

import pytest


# --- Kiểm thử HT-01 (4 nhánh độc lập) ---
def test_ht01_branch1_non_integer_qty():
    res = ht01_validate_add_to_cart_qty("abc", 10)
    assert res["valid"] is False and res["code"] == "ERR_NOT_INTEGER"


def test_ht01_branch2_zero_and_negative_qty():
    assert ht01_validate_add_to_cart_qty(0, 10)["code"] == "ERR_NON_POSITIVE_QTY"
    assert ht01_validate_add_to_cart_qty(-5, 10)["code"] == "ERR_NON_POSITIVE_QTY"


def test_ht01_branch3_exceeds_stock_warning():
    res = ht01_validate_add_to_cart_qty(5000, 10)
    assert res["valid"] is True and res["mark_asterisk"] is True


def test_ht01_branch4_valid_in_stock():
    res = ht01_validate_add_to_cart_qty(2, 10)
    assert res["valid"] is True and res["mark_asterisk"] is False


# --- Kiểm thử HT-02 (5 nhánh độc lập) ---
def test_ht02_branch1_missing_policy():
    res = ht02_validate_register_credentials("0912345678", "Test@123", "Test@123", False)
    assert res["valid"] is False and "Privacy Policy" in res["error"]


def test_ht02_branch2_invalid_phone_letters_or_length():
    assert ht02_validate_register_credentials("abcdef@#$", "Test@123", "Test@123", True)["valid"] is False
    assert ht02_validate_register_credentials("09", "Test@123", "Test@123", True)["valid"] is False


def test_ht02_branch3_password_out_of_bounds_3_and_21():
    assert ht02_validate_register_credentials("0912345678", "123", "123", True)["valid"] is False
    assert ht02_validate_register_credentials("0912345678", "A" * 21, "A" * 21, True)["valid"] is False


def test_ht02_branch4_password_confirm_mismatch():
    res = ht02_validate_register_credentials("0912345678", "Test@123", "Khac@999", True)
    assert res["valid"] is False and "does not match" in res["error"]


def test_ht02_branch5_all_valid():
    res = ht02_validate_register_credentials("0912345678", "Test@1234", "Test@1234", True)
    assert res["valid"] is True


# --- Kiểm thử HT-03 (4 nhánh độc lập) ---
def test_ht03_branch1_empty_cart_raises():
    with pytest.raises(ValueError):
        ht03_calculate_checkout_order_total(0, 5.0)


def test_ht03_branch2_invalid_coupon_raises():
    with pytest.raises(ValueError):
        ht03_calculate_checkout_order_total(100.0, 5.0, coupon_percent=120)


def test_ht03_branch3_standard_hp_lp3065_checkout():
    res = ht03_calculate_checkout_order_total(100.00, 5.00, coupon_percent=0, tax_rate=0.0)
    assert res["total"] == 105.00 and res["shipping"] == 5.00


def test_ht03_branch4_full_100_percent_coupon_zero_shipping():
    res = ht03_calculate_checkout_order_total(100.00, 5.00, coupon_percent=100, tax_rate=0.0)
    assert res["total"] == 0.00 and res["shipping"] == 0.00


# --- Kiểm thử HT-04 (4 nhánh độc lập) ---
def test_ht04_branch1_missing_order_or_product():
    res = ht04_validate_return_request("", "HP LP3065", 1, "2026-12-15")
    assert res["valid"] is False and "Order ID" in res["error"]


def test_ht04_branch2_missing_return_reason():
    res = ht04_validate_return_request("8592", "HP LP3065", None, "2026-12-15")
    assert res["valid"] is False and "reason" in res["error"]


def test_ht04_branch3_future_date_2099_rejected():
    res = ht04_validate_return_request("8592", "HP LP3065", 1, "2099-12-31")
    assert res["valid"] is False and "future" in res["error"]


def test_ht04_branch4_valid_return_request():
    res = ht04_validate_return_request("8592", "HP LP3065", 1, "2026-12-15")
    assert res["valid"] is True and res["status"] == "Awaiting Products"