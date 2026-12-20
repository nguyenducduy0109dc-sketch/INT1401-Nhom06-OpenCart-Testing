"""Cụm 3 – Phạm Văn Khang. TC-61, 62, 64, 65 và 68 chạy thủ công."""
import pytest

from pages.cum2_cum3_locators import ProductReviewLocators as Review
from pages.search_review_page import SearchReviewPage, VerificationPending

MACS = ["MacBook", "MacBook Air", "MacBook Pro"]
NAME_ERROR = "Review Name must be between 3 and 25 characters!"
TEXT_ERROR = "Review Text must be between 25 and 1000 characters!"
COMMENT = "Sản phẩm có màn hình rõ nét và dễ sử dụng."
TEXT_25 = "San pham tot, de su dung!"


@pytest.fixture(scope="module")
def availability():
    return {}


@pytest.fixture
def page(request, availability):
    if "blocked" in availability:
        pytest.skip(availability["blocked"])
    shop = SearchReviewPage(request.getfixturevalue("driver"), timeout=30)
    try:
        shop.home()
    except VerificationPending as error:
        availability["blocked"] = str(error)
        pytest.skip(str(error))
    return shop


def check_review(page, name, text, stars, error=None):
    classes, message = page.submit_review(name, text, stars)
    assert ("alert-danger" if error else "alert-success") in classes.split(), message
    assert (error or "Thank you for your review") in message


def test_tc50_search_exact_keyword_macbook(page):
    """YC-14 – Tìm đúng ba mẫu MacBook bằng Enter trên dữ liệu demo."""
    page.search_from_header("MacBook", enter=True)
    assert sorted(page.titles()) == MACS


def test_tc51_search_case_insensitive_macbook(page):
    """YC-14 – So sánh kết quả chữ thường và chữ hoa."""
    page.search_from_header("macbook")
    lower = sorted(page.titles())
    page.search_from_header("MACBOOK", enter=True)
    assert lower == sorted(page.titles()) == MACS


def test_tc52_search_partial_keyword_canon(page):
    """YC-14 – Từ khóa là một phần tên sản phẩm."""
    page.search_from_header("Canon")
    titles = page.titles()
    assert "Canon EOS 5D" in titles
    assert all("canon" in title.casefold() for title in titles)


def test_tc53_search_trim_leading_trailing_spaces(page):
    """YC-14 – Hai dấu cách ở mỗi đầu không làm đổi kết quả."""
    page.search_from_header("MacBook")
    baseline = sorted(page.titles())
    page.search_from_header("  MacBook  ")
    assert sorted(page.titles()) == baseline == MACS


def test_tc54_search_empty_and_special_characters(page):
    """YC-14 – Chuỗi rỗng và ký tự đặc biệt."""
    for keyword in ("", "@#$%^&*"):
        page.search_from_header(keyword)
        page.no_results()


def test_tc55_search_nonexistent_keyword_xyz999(page):
    """YC-14 – Từ khóa không tồn tại."""
    page.search_from_header("XYZ999")
    page.no_results()


def test_tc56_search_in_product_descriptions(page):
    """YC-15 – Chỉ tìm được cụm từ khi tìm trong mô tả."""
    keyword = "Intel Core 2 Duo"
    page.search_from_header(keyword, enter=True)
    page.advanced(keyword)
    page.no_results()
    page.advanced(keyword, description=True)
    matches = page.titles()
    assert matches and keyword.casefold() not in matches[0].casefold()
    page.open_card(matches[0])
    assert keyword.casefold() in page.description().casefold()


def test_tc57_search_category_with_subcategories(page):
    """YC-15 – Tìm iMac trong danh mục con của Desktops."""
    page.search_from_header("iMac", enter=True)
    page.advanced("iMac", "Desktops")
    assert "iMac" not in page.titles()
    page.advanced("iMac", "Desktops", sub=True)
    assert "iMac" in page.titles()


def test_tc58_search_cross_category_mismatch(page):
    """YC-15 – Loại màn hình Apple khi lọc theo điện thoại."""
    page.search_from_header("Apple", enter=True)
    monitor = 'Apple Cinema 30"'
    assert monitor in page.titles()
    page.advanced("Apple", "Phones & PDAs")
    assert monitor not in page.titles()


def test_tc59_sort_category_by_name_az_and_za(page):
    """YC-16 – Kiểm tra cả hai chiều sắp xếp tên trong Desktops."""
    page.category()
    original = page.titles()
    assert all(original) and len(set(original)) >= 2
    expected = sorted(original, key=str.casefold)
    page.sort("Name (A - Z)")
    assert page.titles() == expected
    page.sort("Name (Z - A)")
    assert page.titles() == expected[::-1]


def test_tc60_sort_category_by_price_asc_and_desc(page):
    """YC-16 – Sắp xếp theo giá bán USD, kể cả giá giảm."""
    page.ensure_usd()
    page.category(laptops=True)
    names, prices = page.titles(), page.prices()
    assert len(names) == len(prices) and len(set(prices)) >= 2
    initial = sorted(zip(names, prices))
    for option, reverse in [("Price (Low > High)", False), ("Price (High > Low)", True)]:
        page.sort(option)
        actual = page.prices()
        assert actual == sorted(prices, reverse=reverse)
        assert sorted(zip(page.titles(), actual)) == initial


def test_tc63_detail_product_information_and_unbroken_images(page):
    """YC-17 – Đối chiếu thông tin, giá, thuế và ảnh MacBook."""
    page.ensure_usd()
    # Trạng thái đã đối chiếu trên TutorialsNinja ngày 20/12/2026.
    page.macbook_details(expected_stock="Out Of Stock")


def test_tc66_compare_two_products(page):
    """YC-18 – So sánh hai sản phẩm và kiểm tra từng cột."""
    page.search_from_header("MacBook", enter=True)
    assert page.compare_count() == 0
    for count, name in enumerate(MACS[:2], 1):
        page.add_compare(name, count)
    table = page.comparison()
    assert table["Product"] == MACS[:2]
    assert table["Brand"] == ["Apple", "Apple"]
    for field in ("Price", "Model", "Summary"):
        assert len(table[field]) == 2 and all(table[field])
    assert len(set(table["Model"])) == 2


def test_tc67_compare_max_four_products_limit(page):
    """YC-18 – Sản phẩm thứ năm thay sản phẩm đầu tiên."""
    page.search_from_header("MacBook", enter=True)
    assert page.compare_count() == 0
    for count, name in enumerate(MACS, 1):
        page.add_compare(name, count)
    for name in ("iMac", "HP LP3065"):
        page.search_from_header(name, enter=True)
        page.add_compare(name, 4)
    assert page.comparison()["Product"] == ["MacBook Air", "MacBook Pro", "iMac", "HP LP3065"]


def test_tc69_review_name_lower_boundary_2_and_3_chars(page):
    """YC-19 – Tên 2 ký tự bị từ chối, sửa thành 3 ký tự ngay trên form."""
    page.start_review("An", COMMENT, 5)
    check_review(page, "An", COMMENT, 5, NAME_ERROR)
    page.reviewer_name_box = "Anh"
    check_review(page, "Anh", COMMENT, 5)


def test_tc70_review_name_over_max_26_chars(page):
    """YC-19 – Tên 26 ký tự bị từ chối, xóa Z để kiểm tra biên 25."""
    name = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    assert len(name) == 26
    page.start_review(name, COMMENT, 4)
    check_review(page, name, COMMENT, 4, NAME_ERROR)
    page.remove_last(Review.REVIEW_NAME_INPUT)
    check_review(page, name[:-1], COMMENT, 4)


def test_tc71_review_text_under_min_24_chars(page):
    """YC-19 – Nội dung 24 ký tự bị từ chối."""
    text = TEXT_25[:-1]
    assert len(text) == 24
    page.start_review("Khang N06", text, 5)
    check_review(page, "Khang N06", text, 5, TEXT_ERROR)


def test_tc72_review_text_at_min_25_chars(page):
    """YC-19 – Chấp nhận đúng 25 ký tự."""
    assert len(TEXT_25) == 25
    page.start_review("Khang N06", TEXT_25, 5)
    check_review(page, "Khang N06", TEXT_25, 5)


def test_tc73_review_text_upper_boundary_1000_and_1001_chars(page):
    """YC-19 – Xóa ký tự cuối sau khi nội dung 1.001 ký tự bị từ chối."""
    text = TEXT_25 * 40
    assert len(text) == 1000 and len(text + "X") == 1001
    page.start_review("Khang N06", text + "X", 5)
    check_review(page, "Khang N06", text + "X", 5, TEXT_ERROR)
    page.remove_last(Review.REVIEW_TEXT_AREA)
    check_review(page, "Khang N06", text, 5)


def test_tc74_review_missing_rating_selection(page):
    """YC-20 – Không chọn số sao."""
    text = "Sản phẩm dễ sử dụng và có màn hình rõ nét."
    page.start_review("Khang", text, None)
    check_review(page, "Khang", text, None, "Please select a review rating!")
