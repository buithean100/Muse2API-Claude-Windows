# Muse2API Claude Windows

Bộ cài cộng đồng dành cho Windows 11, kết nối Claude Desktop và Claude Code với Muse qua Muse2API. Dự án độc lập với Anthropic và Muse.

## Cài đặt

1. Tải file **Muse2API_FIX_PYTHON_VERIFY_Claude_Win11.bat** và **SHA256SUMS.txt** từ [bản phát hành](https://github.com/buithean100/Muse2API-Claude-Windows/releases/latest). Hoặc tự dựng từ mã nguồn bên dưới.
2. Mở PowerShell trong thư mục tải về và đối chiếu kết quả của `Get-FileHash .\Muse2API_FIX_PYTHON_VERIFY_Claude_Win11.bat` với SHA256SUMS.txt.
3. Nhấp đúp file BAT. Cần Internet và Windows PowerShell. Bộ cài sẽ thử bổ sung WinGet, Python và các thành phần còn thiếu. Windows có thể yêu cầu xác nhận quyền cài đặt.
4. Đăng nhập Muse trong cửa sổ trình duyệt riêng. Chờ bảng kết quả cuối cùng. Nếu gặp dấu đỏ, xem tên bước và thông báo ngay phía trên.
5. Trong Claude Desktop, chọn **Code → Choose folder** và mở `%USERPROFILE%\Documents\Claude-Projects` hoặc thư mục dự án mong muốn. Chạy lệnh trong đúng thư mục chứa tệp.

## Những thay đổi trên máy

- Thư mục ứng dụng mặc định là `%USERPROFILE%\muse2api`. Gateway dùng địa chỉ cục bộ `127.0.0.1:18610` theo mặc định. Bộ cài tạo mục khởi động cùng Windows `Muse2API_AutoStart.vbs`.
- Bộ cài cập nhật cấu hình Claude, MCP, skill, hook và agent. Hãy sao lưu cấu hình Claude đang dùng trước khi cài. Mốc 200.000 token dành cho tự động tóm tắt, giới hạn thực tế còn tùy dịch vụ.
- Nội dung gửi qua gateway có thể được chuyển tới Muse. Chỉ sử dụng dự án được phép chia sẻ. Kiểm tra quyền sửa tệp và chạy lệnh trong Claude.
- Giữ kín file .env, hồ sơ trình duyệt, cookie và bản sao lưu. Khi báo lỗi, hãy che thông tin cá nhân và khóa truy cập.

## Dựng và kiểm thử

Dùng Python 3.10 trở lên với thư viện chuẩn. Tại thư mục gốc đã giải nén, chạy PowerShell như sau.

```powershell
python build.py
.\dist\Muse2API_FIX_PYTHON_VERIFY_Claude_Win11.bat --self-test
```

File BAT và mã SHA-256 nằm trong `dist`. Chế độ tự kiểm thử dùng thư mục tạm để kiểm tra triển khai, chạy lại, bảo toàn cấu hình và cú pháp Python. Chưa xác minh toàn bộ quá trình trên Windows 11 mới cài.

## Đóng góp và giấy phép

Phần khởi chạy nằm trong `launcher.cmd.in` và `bootstrap.ps1.in`. Logic cài đặt nằm ở `payload/install.py`. Khi thêm tệp vào `payload`, cập nhật `manifest.txt` theo thứ tự chữ cái và chạy lại kiểm thử. Không thêm dữ liệu lấy từ thư mục cài đặt cá nhân.

Dựa trên [Muse2API 0.6.0 của www222fff](https://github.com/www222fff/muse2api/tree/c975324ad7e62af2fc8f0490cedd23937a4613d2), có điều chỉnh cho Windows và Claude. Mã nguồn phát hành theo [giấy phép MIT](LICENSE). Các ứng dụng và dịch vụ bên ngoài có điều khoản riêng.
