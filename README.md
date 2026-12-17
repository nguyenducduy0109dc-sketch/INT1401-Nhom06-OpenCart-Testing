# ĐỒ ÁN KIỂM THỬ PHẦN MỀM (INT1401) — NHÓM 06
## Đề tài DT05: Kiểm thử Cổng Thương mại Điện tử Quy mô nhỏ (OpenCart 3.0)

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![Selenium](https://img.shields.io/badge/Selenium-4.x-brightgreen.svg)](https://selenium-python.readthedocs.io/)
[![Pytest](https://img.shields.io/badge/Pytest-HTML%20Report-orange.svg)](https://docs.pytest.org/)
[![AUT](https://img.shields.io/badge/AUT-OpenCart%203.0%20Sandbox-purple.svg)](https://tutorialsninja.com/demo/)

---

### 1. Tổng quan Dự án & Đối tượng Kiểm thử (AUT)
* **Hệ thống kiểm thử (AUT):** Cổng thương mại điện tử mẫu OpenCart 3.0 tại [`https://tutorialsninja.com/demo/`](https://tutorialsninja.com/demo/).
* **Quy mô Hồ sơ Kiểm thử:** **125 Test Cases** chia đều cho 5 cụm chức năng (25 TCs / thành viên).
  * **Kiểm thử Tự động (Selenium WebDriver + Pytest POM):** **108 / 125 TCs (`86,4%`)** — Áp dụng trọn vẹn kiến thức thực hành từ **Tuần 6 đến Tuần 11**.
  * **Kiểm thử Thủ công (Manual Testing):** **17 / 125 TCs (`13,6%`)** — Dành cho các kịch bản đánh giá thẩm mỹ UX/UI mắt nhìn, đo hiệu năng F12 Network (`Disable cache`), Responsive Device Toolbar và Pentest bảo mật (`XSS / SQLi`).
  * **Kiểm thử Hộp trắng (White-box & Branch Coverage):** **04 mô-đun cốt lõi (`HT-01` → `HT-04`)** đo độ phủ câu lệnh và độ phủ nhánh bằng `pytest-cov`.
* **Giải trình giới hạn môi trường (`RR-03`):** Do môi trường Sandbox công cộng khóa quyền truy cập trang quản trị `/admin`, nhóm đã ghi nhận rủi ro `RR-03` trong Kế hoạch kiểm thử và thay thế bằng phân hệ **Đối tác Tiếp thị Liên kết (Affiliate Program & Tracking Generator)** cùng kiểm thử Phi chức năng trên Storefront.

---

### 2. Bảng Phân công Nhiệm vụ & Kết quả Thực thi (125 Test Cases)

| Thành viên | Cụm phụ trách | Phạm vi Mã TC | Tự động | Chạy tay | Kết quả (`Pass / Fail`) | Mã Bug phát hiện |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Nguyễn Đức Duy** *(Nhóm trưởng)* | **Cụm 1:** Giỏ hàng, Coupon, Gift Certificate & Ước tính Ship | `TC-00` → `TC-24` (25 ca) | 23 | 02 | **21 Pass / 04 Fail** | `BUG-01`, `BUG-02`, `BUG-03`, `BUG-04` |
| **Nguyễn Tùng Anh** | **Cụm 2:** Đăng ký, Đăng nhập, Khóa tạm & Sổ địa chỉ | `TC-25` → `TC-49` (25 ca) | 25 | 00 | **23 Pass / 02 Fail** | `BUG-05`, `BUG-06` |
| **Phạm Văn Khang** | **Cụm 3:** Tìm kiếm, Lọc danh mục, So sánh & Review | `TC-50` → `TC-74` (25 ca) | 20 | 05 | **25 Pass / 00 Fail** | — |
| **Nguyễn Duy Anh** | **Cụm 4:** Checkout 6 bước, Lịch sử đơn, Đổi trả & Hộp trắng | `TC-75` → `TC-99` (25 ca) | 25 | 00 | **24 Pass / 01 Fail** | `BUG-07` |
| **Dương Huy Phương** | **Cụm 5:** Affiliate, Tiền tệ, Hiệu năng F12, GUI & Bảo mật | `TC-100` → `TC-124` (25 ca) | 15 | 10 | **25 Pass / 00 Fail** | — |
| **TỔNG TOÀN NHÓM** | **05 Cụm Chức năng & Phi chức năng** | **125 Test Cases** | **108 (`86,4%`)** | **17 (`13,6%`)** | **118 Pass (`94,4%`) / 07 Fail (`5,6%`)** | **07 Bugs thực tế** |

---

### 3. Ánh xạ Kỹ thuật Giáo trình Tuần 6 – Tuần 11 trong Mã nguồn

| Tuần học | Kỹ thuật theo tài liệu `selenium-python.readthedocs.io` | Tệp mã nguồn áp dụng thực tế trong dự án |
| :--- | :--- | :--- |
| **Tuần 6** | • Phím đặc biệt `Keys.TAB`, `Keys.ENTER`, `clear()`, `get_attribute("value")`<br>• `Select` dropdown (`select_by_visible_text`, `select_by_value`, `select_by_index`), `is_selected()`<br>• Đủ 8 chiến lược định vị `By` (`ID, NAME, XPATH, LINK_TEXT, PARTIAL_LINK_TEXT, TAG_NAME, CLASS_NAME, CSS_SELECTOR`) | `pages/login_page.py` (`TC-43`), `pages/cart_page.py` (`TC-06, TC-19`), `pages/cum1_cum4_cum5_locators.py`, `pages/cum2_cum3_locators.py` |
| **Tuần 7** | • `WebDriverWait` + `expected_conditions` (`visibility_of_element_located`, `staleness_of`, `url_contains`)<br>• **Custom Wait Class cài đặt `__call__(self, driver)`**<br>• Bắt hộp thoại `EC.alert_is_present()` & `switch_to.alert.accept()` | `pages/elements.py` (`ZoneOptionsLoaded`, `AjaxAlertAppeared`, `CartHeaderTextChanged`, `AccordionStepExpanded`, `TrackingValuePopulated`), `pages/account_page.py` (`TC-49`) |
| **Tuần 8 & 10** | • Di chuột menu đa cấp `ActionChains(driver).move_to_element().perform()`<br>• Cuộn trang JS `scrollIntoView`, chụp toàn màn hình `save_screenshot` & chụp riêng phần tử **`element.screenshot()`**<br>• Quản lý phiên `get_cookies()`, `delete_all_cookies()`, `driver.back()`, `driver.refresh()` | `pages/search_review_page.py` (`TC-59, TC-60`), `test_cum2_account.py` (`BUG-05-element.png`), `test_cum3_search_review.py` (`TC-66-table-element.png`), `test_cum5_affiliate_currency.py` (`TC-124`) |
| **Tuần 9** | • Bóc tách bảng `<table>` qua `By.TAG_NAME` (`tr`, `td`) và kiểm chứng thứ tự sắp xếp bằng `sorted()`<br>• Kiểm tra ảnh không bị gãy (`arguments[0].complete && arguments[0].naturalWidth > 0`) | `pages/cart_page.py` (`TC-02, TC-15`), `pages/search_review_page.py` (`TC-59, TC-60, TC-63, TC-66, TC-67`), `pages/checkout_return_page.py` (`TC-88, TC-91`) |
| **Tuần 11** | • Kiến trúc **Page Object Model (Mục 6.1 – 6.4)**: Test Suites, Page Classes, Descriptor **`BasePageElement` (`__set__`, `__get__`)**, tách lớp `Locators` riêng và `conftest.py` xuất `pytest-html` | Toàn bộ cây thư mục `kichban_tu_dong/` & `kichban_tu_dong/pages/` |

---

### 4. Cấu trúc Thư mục Kho lưu trữ (Repository Structure)

```text
INT1401-Nhom06-OpenCart-Testing/
├── anh/                                    # Kho ảnh chụp bằng chứng thực tế (TC-xx-L2.png & BUG-01..BUG-07.png)
├── bao_cao_chay/                           # 05 tệp Báo cáo tự động HTML độc lập (--self-contained-html)
│   ├── cum1_selenium_L2.html
│   ├── cum2_account_L2.html
│   ├── cum3_search_review_L2.html
│   ├── cum4_checkout_return_L2.html
│   └── cum5_affiliate_currency_L2.html
├── do_phu/                                 # Báo cáo đo độ phủ nhánh Hộp trắng (pytest-cov HTML & kịch bản HT-01..04)
├── kichban_tu_dong/                        # Mã nguồn Pytest + Selenium POM (108 Test Cases)
│   ├── pages/
│   │   ├── base_page.py                    # Lớp cơ sở dùng chung
│   │   ├── elements.py                     # Descriptor BasePageElement (6.3) & 5 lớp Custom Wait __call__
│   │   ├── locators.py                     # Định vị gốc Cụm 1
│   │   ├── cum1_cum4_cum5_locators.py      # Định vị mở rộng Cụm 1, Cụm 4, Cụm 5 (6.4)
│   │   ├── cum2_cum3_locators.py           # Định vị Cụm 2, Cụm 3 đủ 8 chiến lược By.* (6.4)
│   │   ├── product_page.py                 # POM Trang Chi tiết sản phẩm
│   │   ├── cart_page.py                    # POM Trang Giỏ hàng, Coupon & Ước tính phí vận chuyển
│   │   ├── voucher_page.py                 # POM Trang Mua phiếu quà tặng (Gift Certificate)
│   │   ├── login_page.py                   # POM Trang Đăng nhập & Quên mật khẩu
│   │   ├── account_page.py                 # POM Trang Đăng ký, Hồ sơ & Sổ địa chỉ
│   │   ├── search_review_page.py           # POM Trang Tìm kiếm, Danh mục, So sánh & Đánh giá
│   │   ├── checkout_return_page.py         # POM Trang Thanh toán 6 bước, Lịch sử đơn & Đổi trả
│   │   └── affiliate_currency_page.py      # POM Trang Đối tác Affiliate & Chuyển đổi tiền tệ
│   ├── conftest.py                         # Cấu hình WebDriver Fixture & Hook chụp ảnh tự động khi Fail
│   ├── requirements.txt                    # Danh sách thư viện cài đặt
│   ├── test_cum1_cart_voucher.py           # 23 ca tự động Cụm 1
│   ├── test_cum2_account.py                # 25 ca tự động Cụm 2
│   ├── test_cum3_search_review.py          # 20 ca tự động Cụm 3
│   ├── test_cum4_checkout_return.py        # 25 ca tự động Cụm 4
│   └── test_cum5_affiliate_currency.py     # 15 ca tự động Cụm 5
└── README.md
```

---

### 5. Hướng dẫn Cài đặt & Chạy Kịch bản Kiểm thử

#### Bước 1: Cài đặt thư viện cần thiết
```powershell
pip install -r kichban_tu_dong/requirements.txt
pip install pytest-cov
```

#### Bước 2: Chạy từng cụm chức năng và xuất báo cáo HTML
```powershell
# Cụm 1 (23 ca tự động)
pytest kichban_tu_dong/test_cum1_cart_voucher.py --html=bao_cao_chay/cum1_selenium_L2.html --self-contained-html -v

# Cụm 2 (25 ca tự động)
pytest kichban_tu_dong/test_cum2_account.py --html=bao_cao_chay/cum2_account_L2.html --self-contained-html -v

# Cụm 3 (20 ca tự động)
pytest kichban_tu_dong/test_cum3_search_review.py --html=bao_cao_chay/cum3_search_review_L2.html --self-contained-html -v

# Cụm 4 (25 ca tự động)
pytest kichban_tu_dong/test_cum4_checkout_return.py --html=bao_cao_chay/cum4_checkout_return_L2.html --self-contained-html -v

# Cụm 5 (15 ca tự động)
pytest kichban_tu_dong/test_cum5_affiliate_currency.py --html=bao_cao_chay/cum5_affiliate_currency_L2.html --self-contained-html -v
```

#### Bước 3: Chạy kiểm thử Hộp trắng & xuất báo cáo Độ phủ nhánh (`do_phu/`)
```powershell
pytest do_phu/kichban_hop_trang_dophu.py --cov=do_phu.kichban_hop_trang_dophu --cov-branch --cov-report=html:do_phu/htmlcov -v
```
