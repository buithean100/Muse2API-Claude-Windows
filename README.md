# Muse2API Claude Windows

Bộ cài cộng đồng dành cho Windows 11, kết nối Claude Desktop và Claude Code với Muse qua Muse2API. Dự án độc lập với Anthropic và Muse.

## Cài đặt

1. Tải file **Muse2API_FIX_PYTHON_VERIFY_Claude_Win11.bat** và **SHA256SUMS.txt** từ [bản phát hành](https://github.com/buithean100/Muse2API-Claude-Windows/releases/latest). Hoặc tự dựng từ mã nguồn bên dưới.
2. Mở PowerShell trong thư mục tải về và đối chiếu kết quả của `Get-FileHash .\Muse2API_FIX_PYTHON_VERIFY_Claude_Win11.bat` với SHA256SUMS.txt.
3. Nhấp đúp file BAT. Cần Internet và Windows PowerShell. Bộ cài sẽ thử bổ sung WinGet, Python và các thành phần còn thiếu. Windows có thể yêu cầu xác nhận quyền cài đặt.
4. Đăng nhập Muse trong cửa sổ trình duyệt riêng. Chờ bảng kết quả cuối cùng. Nếu gặp dấu đỏ, xem tên bước và thông báo ngay phía trên.
5. Trong Claude Desktop, chọn **Code → Choose folder** và mở `%USERPROFILE%\Documents\Claude-Projects` hoặc thư mục dự án mong muốn. Chạy lệnh trong đúng thư mục chứa tệp.

## Lấy Admin Key và đăng nhập Dashboard

Thực hiện trên máy đã cài Muse2API, bằng tài khoản Windows dùng khi cài đặt. Windows tự thay `%USERPROFILE%` bằng đường dẫn thư mục cá nhân của bạn.

### Mở Dashboard từ Claude Code (từ v1.1.0)

Nếu đang dùng v1.0.0, tải **file BAT mới** từ [Releases](https://github.com/buithean100/Muse2API-Claude-Windows/releases/latest) và chạy lại trên cùng tài khoản Windows. Sau khi cài xong, khởi động lại Windows để gateway và Claude nạp mã mới, rồi mở phiên Claude Code mới.

1. Gõ `/muse-dashboard`. Bạn cũng có thể nhắn “Mở Dashboard Muse2API giúp tôi”.
2. Ở bước quyết định hành động (agent decision step), Claude có thể gọi công cụ `muse_open_dashboard` của MCP `muse-ai`. Nếu Claude hỏi quyền dùng công cụ, kiểm tra tên rồi cho phép.
3. Windows hỏi bạn có muốn mở Dashboard và thay nội dung clipboard bằng Admin Key hay không. Chọn **Yes** để mở tiện ích trên máy, hoặc **No** để hủy.
4. Tại trang Dashboard cục bộ, bấm vào ô **Admin key**, nhấn **Ctrl + V** rồi chọn **Sign in**.

Công cụ chỉ trả trạng thái cho Claude. Không dán khóa vào chat. Sau khi đăng nhập, bạn có thể sao chép văn bản khác để thay nội dung clipboard.

### Mở từ Desktop

Nhấp đúp **Muse2API Dashboard** trên Desktop. Lối tắt chạy trực tiếp tiện ích sao chép khóa và mở trình duyệt. Nếu chưa thấy lối tắt hoặc Claude chưa nhận công cụ, dùng cách bên dưới.

### Mở bằng Windows + R

1. Nhấn **Windows + R**, dán lệnh sau rồi nhấn **Enter**.

   ```text
   "%USERPROFILE%\muse2api\OPEN_DASHBOARD_COPY_KEY.bat"
   ```

2. Tệp BAT tự sao chép Admin Key vào bộ nhớ tạm và mở Dashboard trong trình duyệt.
3. Nếu thấy màn hình **Sign in**, bấm vào ô **Admin key**, nhấn **Ctrl + V** rồi chọn **Sign in**.

### Cách lấy khóa thủ công

1. Nhấn **Windows + R**, nhập lệnh sau rồi nhấn **Enter**.

   ```text
   notepad "%USERPROFILE%\muse2api\.env"
   ```

2. Tìm dòng `MUSE2API_ADMIN_KEY=`. Chỉ sao chép giá trị sau dấu `=`.
3. Mở [Dashboard trên máy của bạn](http://127.0.0.1:18610/dashboard), dán khóa vào ô **Admin key** rồi chọn **Sign in**. Nếu đã đổi cổng, thay `18610` bằng giá trị `MUSE2API_PORT` trong tệp `.env`.

> **Giữ kín Admin Key.** Bộ cài tạo khóa riêng cho mỗi lần cài mới. Đừng chia sẻ khóa, tệp `.env` hoặc ảnh chụp có chứa khóa.

### Nếu không đăng nhập được

- **Admin key is incorrect.** Chạy lại tệp BAT ở trên và dán ngay vào ô **Admin key**. Dùng `MUSE2API_ADMIN_KEY` của máy này. Khóa `MUSE2API_API_KEY` dùng cho Claude Code và các ứng dụng gọi API.
- **Trình duyệt báo từ chối kết nối.** Nếu gateway chưa chạy, nhấn **Windows + R**, nhập `"%USERPROFILE%\muse2api\START_MUSE2API.bat"` rồi nhấn **Enter**. Giữ cửa sổ đó mở và tải lại Dashboard.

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
