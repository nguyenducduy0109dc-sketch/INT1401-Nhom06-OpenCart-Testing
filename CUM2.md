# Cụm 2 · Đăng ký, đăng nhập và quản lý tài khoản

Bản cập nhật từ Selenium V3 của nhóm 06. Chạy bằng Python 3.11+ và Chrome.
Chạy riêng 25 ca bằng đường dẫn test_cum2_account.py bên dưới.

| Story | Phạm vi | Testcase |
|---|---|---|
| DT05-48 | Đăng ký | TC-25 đến TC-33 |
| DT05-49 | Đăng nhập | TC-34 đến TC-37 |
| DT05-50 | Đăng xuất | TC-38 đến TC-39 |
| DT05-51 | Quên mật khẩu | TC-40 và TC-41 |
| DT05-52 | Hồ sơ | TC-42 và TC-43 |
| DT05-53 | Đổi mật khẩu | TC-44 và TC-45 |
| DT05-54 | Sổ địa chỉ | TC-46 đến TC-49 |

## Chạy trên Windows

Mở PowerShell tại thư mục chứa kichban_tu_dong. Kiểm tra danh sách trước khi chạy.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r kichban_tu_dong/requirements.txt
.\.venv\Scripts\python.exe -m pytest kichban_tu_dong/test_cum2_account.py --collect-only -q
```

Các lệnh thực thi sau thao tác trên TutorialsNinja và có thể tạo tài khoản demo. Chỉ chạy trong phạm vi được phép. Mật khẩu tài khoản tạm được sinh ngẫu nhiên cho mỗi tiến trình. Với các ca kiểm tra biên, mã dùng chuỗi đúng độ dài cần thử.

```powershell
New-Item -ItemType Directory -Force bao_cao_chay | Out-Null
$run = Get-Date -Format 'yyyyMMdd_HHmmss'
.\.venv\Scripts\python.exe -m pytest kichban_tu_dong/test_cum2_account.py --headless --round=$run --html=bao_cao_chay/$run.html --self-contained-html --junitxml=bao_cao_chay/$run.xml -v -rs
```

- 24 ca tự động. TC-40 mặc định Skip. TC-33 vẫn có thể Fail khi website nhận 21 ký tự dù thông báo giới hạn 4–20 (BUG-06, DT05-89).
- Mỗi lần chạy dùng tên lượt khác nhau. Ảnh toàn trang dùng Chrome DevTools Protocol trong anh/cum2/<tên lượt>. Hook chung có thể lưu thêm ảnh cửa sổ của ca lỗi trong anh/.
- TC-43 kiểm tra cảnh báo Last Name và đối chiếu cả bốn trường sau khi mở lại. Ba ảnh theo thứ tự truoc-sua, loi, ket-qua. Để chạy riêng:

```powershell
.\.venv\Scripts\python.exe -m pytest kichban_tu_dong/test_cum2_account.py -k tc43 --headless --round=TC43_$(Get-Date -Format yyyyMMdd_HHmmss) -v
```

## TC-40 · Xác nhận email thủ công

Dùng hộp thư thử do bạn kiểm soát đã đăng ký trên website demo. Mở hộp thư riêng trước khi chạy. Lệnh gửi một yêu cầu đặt lại mật khẩu. Chỉ nhập địa chỉ email. Không nhập mật khẩu Gmail, OTP hoặc liên kết đặt lại. Không dùng thông tin đăng nhập trong mã nguồn.

```powershell
New-Item -ItemType Directory -Force bao_cao_chay | Out-Null
$run = 'TC40_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
try {
    $env:N06_RESET_EMAIL = (Read-Host 'Email thu da dang ky').Trim()
    $env:N06_CONFIRM_MAIL = '1'
    .\.venv\Scripts\python.exe -m pytest kichban_tu_dong/test_cum2_account.py -k tc40 -s -v -rs --round=$run --html=bao_cao_chay/$run.html --self-contained-html --junitxml=bao_cao_chay/$run.xml
} finally {
    Remove-Item Env:N06_RESET_EMAIL, Env:N06_CONFIRM_MAIL -ErrorAction SilentlyContinue
}
```

Kiểm tra đúng người nhận, thời điểm, thư rác và nội dung liên kết. Ảnh banner chỉ chứng minh phản hồi website. Thời gian chờ cần thống nhất với nhóm.
- yes → Pass khi nhận thư mới có liên kết đặt lại.
- no → Fail khi kết quả không đạt trong điều kiện đã xác nhận.
- blocked → pytest Skip với lý do BLOCKED khi chưa thể xác minh môi trường. Ghi lý do và thời gian chờ khi cập nhật AIO Tests.
- Thiếu xác nhận hoặc sai định dạng email → Skip trước khi mở Chrome. Với dữ liệu thử sai, sửa dữ liệu rồi chạy lại trước khi kết luận về website.

## Bàn giao

Không công bố ảnh, báo cáo, hộp thư hoặc biến môi trường. Kiểm tra các tệp đã được Git theo dõi riêng vì .gitignore chỉ áp dụng cho tệp chưa được theo dõi. Ghi kết quả thực chạy vào DT05-CY-3, giữ lịch sử V3 riêng. Gói này không tự cập nhật Jira.
