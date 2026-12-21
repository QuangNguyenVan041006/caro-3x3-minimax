# Caro 3×3 sử dụng thuật toán Minimax

Bài tập lớn học phần Trí tuệ nhân tạo — Đại học Công nghiệp Hà Nội.

## Chức năng
- Đăng ký, đăng nhập.
- Chơi với máy bằng thuật toán Minimax.
- Chơi người với người trên cùng thiết bị.
- Chọn quân X/O, đổi tiếng Việt/tiếng Anh.
- Lưu lịch sử ván chơi.

## Yêu cầu môi trường

- Python 3 có hỗ trợ Tkinter.
- Máy tính có môi trường giao diện đồ họa để hiển thị cửa sổ trò chơi.
- Chương trình sử dụng các thư viện chuẩn của Python, không cần cài thêm thư viện bằng `pip`.

## Hướng dẫn cài đặt và chạy

### 1. Cài đặt Python

Nếu máy chưa có Python, tải bộ cài từ trang chủ Python và tiến hành cài đặt. Trên Windows, chọn **Add Python to PATH** trong quá trình cài để có thể chạy Python từ Terminal.

Mở PowerShell hoặc Command Prompt và kiểm tra:

```powershell
python --version
```

Nếu cài đặt thành công, lệnh sẽ hiển thị phiên bản Python 3 đang sử dụng. Trên Windows, nếu lệnh `python` không hoạt động, có thể thử `py --version`.

### 2. Kiểm tra Tkinter

Chạy lệnh sau:

```powershell
python -m tkinter
```

Nếu xuất hiện cửa sổ minh họa Tkinter, môi trường đã sẵn sàng. Đóng cửa sổ này trước khi chạy trò chơi.

### 3. Tải mã nguồn và mở thư mục dự án

1. Tải mã nguồn dự án về máy và giải nén nếu tải dưới dạng ZIP.
2. Mở thư mục chứa file `app.py`.
3. Trên Windows, nhấp vào thanh địa chỉ của File Explorer, nhập `powershell` rồi nhấn **Enter** để mở Terminal tại thư mục đó.

Nếu Terminal đang ở thư mục khác, dùng lệnh `cd` với đường dẫn thực tế trên máy, ví dụ:

```powershell
cd "F:\NguyenVanQuang_TriTueNhanTao\caro-3x3-minimax-main"
```

### 4. Khởi chạy trò chơi

Trong thư mục chứa `app.py`, chạy:

```powershell
python app.py
```

Trên Windows, nếu đang sử dụng lệnh `py`, chạy:

```powershell
py app.py
```

Khi chạy thành công, cửa sổ trò chơi sẽ xuất hiện. Trên macOS hoặc Linux, có thể dùng `python3` thay cho `python` trong các lệnh trên.

## Sử dụng lần đầu

1. Chọn **Đăng ký** để tạo tài khoản cục bộ, sau đó đăng nhập; hoặc chọn chế độ khách để chơi ngay.
2. Chọn chế độ chơi với máy hoặc chơi hai người trên cùng thiết bị.
3. Chọn quân X/O và bắt đầu chơi. Người tạo được một hàng gồm ba quân giống nhau theo chiều ngang, dọc hoặc chéo sẽ thắng.
4. Có thể đổi ngôn ngữ tiếng Việt/tiếng Anh và xem lịch sử ván chơi trong giao diện.

Tài khoản và lịch sử được lưu trên máy đang sử dụng. Với cấu hình mặc định trên Windows, file dữ liệu nằm tại `%LOCALAPPDATA%\Caro3x3Minimax\caro_data.json`.

## Một số lỗi thường gặp

| Hiện tượng | Cách xử lý |
| --- | --- |
| Không nhận lệnh `python` | Thử dùng `py` trên Windows. Nếu vẫn không được, kiểm tra lại cài đặt Python và tùy chọn **Add Python to PATH**, sau đó mở lại Terminal. |
| Báo lỗi thiếu `tkinter` hoặc `_tkinter` | Trên Windows, chạy lại bộ cài Python và bổ sung thành phần Tcl/Tk. Trên Linux, cài gói Tkinter tương ứng với Python của bản phân phối đang dùng, rồi kiểm tra lại bằng `python -m tkinter`. |
| Báo lỗi không tìm thấy `app.py` | Mở Terminal trong đúng thư mục chứa `app.py`, hoặc dùng `cd` để chuyển đến thư mục đó trước khi chạy. |
| Báo lỗi không thể mở cửa sổ hoặc không có display | Chạy chương trình trong phiên làm việc có giao diện đồ họa trên máy tính. |
