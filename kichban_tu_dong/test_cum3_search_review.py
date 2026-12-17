# -*- coding: utf-8 -*-
"""
Bộ kịch bản kiểm thử tự động Cụm 3: Tìm kiếm, Sắp xếp, Chi tiết SP, So sánh & Review (20 ca tự động).
Áp dụng đầy đủ kiến thức thực hành Tuần 6 -> Tuần 11:
- Tuần 6 (W1, W2, W3): `Keys.ENTER` trên ô Search, `Select` (`select_by_visible_text`, `select_by_value`, `first_selected_option`),
  kiểm tra `is_selected()` / `is_enabled()`, đa dạng hóa `By.TAG_NAME`, `By.XPATH`, `By.LINK_TEXT`, `By.PARTIAL_LINK_TEXT`.
- Tuần 7 (W2, W4): Điều kiện chờ tự viết `AjaxAlertAppeared` (`__call__`), `EC.staleness_of`, `EC.url_contains`.
- Tuần 8 (W1, W3) & Tuần 10 (W1): `ActionChains.move_to_element()` mở Menu nhiều cấp trên Navbar, cuộn trang & `element.screenshot()`.
- Tuần 9 (W1, W4): Kiểm tra sắp xếp với `sorted()`, đọc bảng `<table>` bằng `By.TAG_NAME` (`tr`, `td`),
  và kiểm tra ảnh không bị hỏng (`naturalWidth > 0`) trên trang Chi tiết sản phẩm.
"""
import os
import pytest
from pages.search_review_page import SearchReviewPage

ANH_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "anh"))
os.makedirs(ANH_DIR, exist_ok=True)


# ==============================================================================
# KBA-08: TÌM KIẾM TỪ KHÓA (HOA/THƯỜNG, TRIM, MÔ TẢ, DANH MỤC CON) (TC-50..TC-58: 9 CA)
# ==============================================================================

def test_tc50_search_exact_keyword_macbook(driver):
    """TC-50: Tìm kiếm sản phẩm khớp chính xác tên ('MacBook') bằng phím Keys.ENTER (Tuần 6 - W1)."""
    page = SearchReviewPage(driver)
    page.search_from_header("MacBook", use_enter_key=True)
    titles = page.get_result_titles()
    assert set(titles) == {"MacBook", "MacBook Air", "MacBook Pro"}, f"Kết quả thực tế: {titles}"
    driver.save_screenshot(os.path.join(ANH_DIR, "TC-50-L2.png"))


def test_tc51_search_case_insensitive_macbook(driver):
    """TC-51: Tìm kiếm không phân biệt chữ hoa / chữ thường ('macbook' & 'MACBOOK')."""
    page = SearchReviewPage(driver)
    page.search_from_header("macbook")
    lower_titles = page.get_result_titles()
    page.search_from_header("MACBOOK")
    upper_titles = page.get_result_titles()
    assert len(lower_titles) == 3 and lower_titles == upper_titles


def test_tc52_search_partial_keyword_canon(driver):
    """TC-52: Tìm kiếm theo một phần từ khóa ('Canon')."""
    page = SearchReviewPage(driver)
    page.search_from_header("Canon")
    titles = page.get_result_titles()
    assert any("Canon EOS 5D" in t for t in titles), f"Không tìm thấy Canon EOS 5D: {titles}"


def test_tc53_search_trim_leading_trailing_spaces(driver):
    """TC-53: Tìm kiếm khi từ khóa dư khoảng trắng đầu/cuối ('  MacBook  ')."""
    page = SearchReviewPage(driver)
    page.search_from_header("  MacBook  ")
    titles = page.get_result_titles()
    if len(titles) != 3:
        driver.save_screenshot(os.path.join(ANH_DIR, "BUG-07.png"))
    assert set(titles) == {"MacBook", "MacBook Air", "MacBook Pro"}, (
        f"Hệ thống không trim khoảng trắng thừa ở từ khóa tìm kiếm! Kết quả trả về: {titles}"
    )


def test_tc54_search_empty_and_special_characters(driver):
    """TC-54: Tìm kiếm khi để trống ô Search hoặc nhập ký tự đặc biệt ('@#$%^&*')."""
    page = SearchReviewPage(driver)
    page.search_from_header("")
    assert "There is no product that matches the search criteria." in page.get_content_text()

    page.search_from_header("@#$%^&*")
    assert "There is no product that matches the search criteria." in page.get_content_text()


def test_tc55_search_nonexistent_keyword_xyz999(driver):
    """TC-55: Tìm kiếm với từ khóa sản phẩm không tồn tại ('XYZ999')."""
    page = SearchReviewPage(driver)
    page.search_from_header("XYZ999")
    assert len(page.get_result_titles()) == 0
    assert "There is no product that matches the search criteria." in page.get_content_text()


def test_tc56_search_in_product_descriptions(driver):
    """TC-56: Tìm kiếm cụm từ trong mô tả SP ('Intel Core 2 Duo')."""
    page = SearchReviewPage(driver)
    page.search_advanced("Intel Core 2 Duo", in_description=False)
    assert len(page.get_result_titles()) == 0

    page.search_advanced("Intel Core 2 Duo", in_description=True)
    titles = page.get_result_titles()
    assert len(titles) >= 1, "Tích Search in product descriptions nhưng không trả về sản phẩm nào!"


def test_tc57_search_category_with_subcategories(driver):
    """TC-57: Tìm kiếm giới hạn Danh mục cha ('Desktops' = ID 20) kèm tích Subcategories."""
    page = SearchReviewPage(driver)
    page.search_advanced("iMac", category_value="20", sub_category=False)
    assert "iMac" not in page.get_result_titles()

    page.search_advanced("iMac", category_value="20", sub_category=True)
    assert "iMac" in page.get_result_titles()


def test_tc58_search_cross_category_mismatch(driver):
    """TC-58: Lọc chéo từ khóa 'Apple' trong danh mục không khớp ('Phones & PDAs' = ID 24)."""
    page = SearchReviewPage(driver)
    page.search_advanced("Apple", category_value="24", sub_category=False)
    titles = page.get_result_titles()
    assert all("Apple Cinema" not in t for t in titles), f"Lọt SP khác danh mục: {titles}"


# ==============================================================================
# KBA-09: SẮP XẾP DANH MỤC (HOVER MENU + SORTED), CHI TIẾT SP (NATURALWIDTH) & SO SÁNH (TC-59, 60, 63, 66, 67)
# ==============================================================================

def test_tc59_sort_category_by_name_az_and_za(driver):
    """
    TC-59: Mở danh mục Desktops qua Menu nhiều cấp ActionChains (Tuần 10 - W1)
    và kiểm tra sắp xếp Tên A-Z / Z-A bằng hàm sorted() (Tuần 9 - W1).
    """
    page = SearchReviewPage(driver)
    page.open_category_and_sort(page.DESKTOPS_CAT_URL, "Name (A - Z)")
    az_titles = page.get_result_titles()
    assert az_titles == sorted(az_titles, key=lambda s: s.lower()), f"Thứ tự A-Z sai: {az_titles}"

    page.sort_current_category("Name (Z - A)")
    za_titles = page.get_result_titles()
    assert za_titles == sorted(za_titles, key=lambda s: s.lower(), reverse=True), f"Thứ tự Z-A sai: {za_titles}"


def test_tc60_sort_category_by_price_asc_and_desc(driver):
    """TC-60: Mở Laptops & Notebooks qua Hover Menu và sắp xếp theo Giá tăng/giảm dần (Tuần 9 - W1)."""
    page = SearchReviewPage(driver)
    page.ensure_usd()
    page.open_category_and_sort(page.LAPTOPS_CAT_URL, "Price (Low > High)")
    low_high = page.get_displayed_main_prices()
    assert len(low_high) >= 2 and low_high == sorted(low_high), f"Giá tăng dần sai: {low_high}"

    page.sort_current_category("Price (High > Low)")
    high_low = page.get_displayed_main_prices()
    assert high_low == sorted(high_low, reverse=True), f"Giá giảm dần sai: {high_low}"


def test_tc63_detail_product_information_and_unbroken_images(driver):
    """
    TC-63: Đối chiếu thông tin trang Chi tiết sản phẩm MacBook (ID=43)
    và kiểm tra toàn bộ ảnh sản phẩm không bị hỏng (`naturalWidth > 0` - Tuần 9 W4).
    """
    page = SearchReviewPage(driver)
    page.ensure_usd()
    page.open_product_detail(43)
    content = page.get_content_text()
    assert "MacBook" in content
    assert "Product 16" in content
    assert "$602.00" in content
    assert ("Ex Tax:$500.00" in content) or ("Ex Tax: $500.00" in content)
    assert page.verify_product_images_not_broken(), "Phát hiện ảnh hỏng (naturalWidth == 0) trên trang MacBook!"


def test_tc66_compare_two_products(driver):
    """
    TC-66: Thêm 2 sản phẩm (MacBook & MacBook Air) vào bảng So sánh, đọc bảng qua By.TAG_NAME (Tuần 9 - W1)
    và chụp ảnh riêng bảng so sánh bằng WebElement.screenshot() (Tuần 8 - W3).
    """
    page = SearchReviewPage(driver)
    page.clear_comparison_table()
    page.add_product_to_compare(43)
    page.add_product_to_compare(44)
    compared = page.get_compared_product_names()
    assert "MacBook" in compared and "MacBook Air" in compared, f"Bảng so sánh thiếu SP: {compared}"
    page.capture_compare_table_screenshot(os.path.join(ANH_DIR, "TC-66-table-element.png"))
    driver.save_screenshot(os.path.join(ANH_DIR, "TC-66-L2.png"))


def test_tc67_compare_max_four_products_limit(driver):
    """TC-67: Kiểm tra giới hạn tối đa 4 sản phẩm trong bảng So sánh khi thêm liên tiếp 5 SP."""
    page = SearchReviewPage(driver)
    page.clear_comparison_table()
    for pid in (43, 44, 45, 41, 47):
        page.add_product_to_compare(pid)
    compared = page.get_compared_product_names()
    assert len(compared) == 4, f"Bảng so sánh vượt quá 4 cột: {compared}"
    assert "HP LP3065" in compared


# ==============================================================================
# KBA-10: PHÂN TÍCH BIÊN TÊN & NỘI DUNG REVIEW (CUSTOM WAIT __CALL__) (TC-69..TC-74: 6 CA)
# ==============================================================================

def test_tc69_review_name_lower_boundary_2_and_3_chars(driver):
    """TC-69: Kiểm tra biên dưới Tên người đánh giá Review (2 ký tự lỗi, 3 ký tự hợp lệ)."""
    page = SearchReviewPage(driver)
    valid_text = "San pham chat luong rat tot, giao hang nhanh!"

    cls_2, msg_2 = page.submit_review(47, reviewer_name="An", review_text=valid_text, rating=5)
    assert "alert-danger" in cls_2
    assert "Review Name must be between 3 and 25 characters!" in msg_2

    cls_3, msg_3 = page.submit_review(47, reviewer_name="Anh", review_text=valid_text, rating=5)
    assert "alert-success" in cls_3
    assert "Thank you for your review" in msg_3


def test_tc70_review_name_over_max_26_chars(driver):
    """TC-70: Kiểm tra vượt biên trên Tên người đánh giá Review (26 ký tự)."""
    page = SearchReviewPage(driver)
    valid_text = "San pham chat luong rat tot, man hinh sang dep!"
    cls_26, msg_26 = page.submit_review(47, reviewer_name="K" * 26, review_text=valid_text, rating=4)
    assert "alert-danger" in cls_26
    assert "Review Name must be between 3 and 25 characters!" in msg_26


def test_tc71_review_text_under_min_24_chars(driver):
    """TC-71: Chặn gửi Nội dung Review dưới biên tối thiểu (24 ký tự)."""
    page = SearchReviewPage(driver)
    cls, msg = page.submit_review(47, reviewer_name="Khang N06", review_text="A" * 24, rating=5)
    assert "alert-danger" in cls
    assert "Review Text must be between 25 and 1000 characters!" in msg


def test_tc72_review_text_at_min_25_chars(driver):
    """TC-72: Gửi Nội dung Review tại đúng biên dưới hợp lệ (25 ký tự)."""
    page = SearchReviewPage(driver)
    cls, msg = page.submit_review(47, reviewer_name="Khang N06", review_text="A" * 25, rating=5)
    assert "alert-success" in cls
    assert "Thank you for your review" in msg
    driver.save_screenshot(os.path.join(ANH_DIR, "TC-72-L2.png"))


def test_tc73_review_text_upper_boundary_1000_and_1001_chars(driver):
    """TC-73: Kiểm tra biên trên Nội dung Review (1001 ký tự chặn, 1000 ký tự thành công)."""
    page = SearchReviewPage(driver)
    cls_1001, msg_1001 = page.submit_review(47, reviewer_name="Khang N06", review_text="B" * 1001, rating=4)
    assert "alert-danger" in cls_1001
    assert "Review Text must be between 25 and 1000 characters!" in msg_1001

    cls_1000, msg_1000 = page.submit_review(47, reviewer_name="Khang N06", review_text="B" * 1000, rating=4)
    assert "alert-success" in cls_1000
    assert "Thank you for your review" in msg_1000


def test_tc74_review_missing_rating_selection(driver):
    """TC-74: Chặn gửi Review khi bỏ trống không chọn điểm sao (Rating)."""
    page = SearchReviewPage(driver)
    valid_text = "San pham dung on dinh, pin khoe va ban phim tot."
    cls, msg = page.submit_review(47, reviewer_name="Khang N06", review_text=valid_text, rating=None)
    assert "alert-danger" in cls
    assert "Please select a review rating!" in msg
