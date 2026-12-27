# Phân tích và thiết kế: đơn thuốc An Khang

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Tạo đơn | Số điện thoại (`str`, bỏ khoảng trắng), chuỗi dòng thuốc (`str`, cách nhau dấu phẩy) | Tạo mã `DTxxxx`, lưu vào `orders` và `by_phone`, in `Đã tạo đơn <MÃ>.` | SĐT sai: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`; dòng thuốc sai: `Lỗi: Dòng thuốc sai dạng: <phần sai>`; thuốc lặp (kể cả khác hoa/thường): `Lỗi: Thuốc lặp trong đơn: <MÃ>`. Sổ đơn và `next` giữ nguyên |
| 2. Tra cứu theo khách | Số điện thoại (`str`), lựa chọn menu phụ (`"1"` hoặc `"2"`) | `"1"`: `Các đơn: <DTxxxx, ...>`; `"2"`: `Mua nhiều nhất: <MÃ> (<tổng>)` (bằng nhau lấy thuốc xuất hiện trước) | Khách chưa có đơn (hoặc đã hủy hết): `Lỗi: Khách <SĐT> chưa có đơn`; SĐT sai: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`; menu phụ sai: `Lựa chọn không hợp lệ.` |
| 3. Hủy đơn | Mã đơn (`str`, không phân biệt hoa/thường) | Xóa khỏi `orders` và `by_phone` (xóa key khách nếu hết đơn), in `Đã hủy đơn của khách <SĐT>.` | Mã không tồn tại (hoặc đã hủy): `Lỗi: Không có đơn <MÃ>` |
| Menu | Lựa chọn chức năng (`str`, kỳ vọng `"1"`–`"4"`) | Gọi chức năng `1`–`3`; chọn `"4"` in `Đang lưu <n> đơn. Tạm biệt!` và thoát | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` (hỏi lại) |

## 2. Luồng chương trình

1. Khởi tạo `book = make_book()` gồm `3` đơn mẫu (`DT0001`, `DT0002`, `DT0003`) với `next = 4`.
2. Vào vòng lặp `while True`: gọi `show_menu()` và đọc `choice = input("Chọn chức năng (1-4): ").strip()`.
3. Nếu `choice == "1"`: đọc `phone_text` và `items_text`, gọi `add_order(book, phone_text, items_text)` để chuẩn hóa và kiểm tra SĐT, kiểm tra từng dòng thuốc (`MÃ xSỐ`, mã 2–8 ký tự chữ/số, số lượng 1–10) và kiểm tra trùng thuốc bằng `set` trước khi cấp mã `DTxxxx` và lưu vào hai dict; bắt `ValueError` để in `Lỗi: <thông báo>`.
4. Nếu `choice == "2"`: đọc `phone_text` và lựa chọn menu phụ `"1"` / `"2"`. Nếu `"1"` gọi `orders_of(book, phone_text)` tra thẳng `book["by_phone"]`; nếu `"2"` gọi `top_medicine(book, phone_text)` cộng dồn số lượng thuốc qua các đơn của riêng khách đó; lựa chọn phụ khác in `Lựa chọn không hợp lệ.`; bắt `ValueError` để in `Lỗi: <thông báo>`.
5. Nếu `choice == "3"`: đọc `order_text`, gọi `cancel_order(book, order_text)` xóa đơn khỏi `orders` và `by_phone` (xóa luôn mục `by_phone[phone]` nếu danh sách đơn rỗng); bắt `ValueError` để in `Lỗi: <thông báo>`.
6. Nếu `choice == "4"`: in `Đang lưu <số đơn> đơn. Tạm biệt!` và `break` thoát vòng lặp.
7. Lựa chọn khác: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` và lặp lại.

## 3. Hai dict sau từng thao tác

Khởi tạo bằng `make_book()`:
- `orders`: `{"DT0001": ("0912345678", [("PARA", 2), ("VITC", 1)]), "DT0002": ("0987654321", [("AMOX", 1)]), "DT0003": ("0912345678", [("VITC", 3)])}`
- `by_phone`: `{"0912345678": ["DT0001", "DT0003"], "0987654321": ["DT0002"]}`

| Thao tác (theo màn hình mẫu & kiểm tra) | `orders` | `by_phone` |
|---|---|---|
| Sau `make_book()` | `{"DT0001": ..., "DT0002": ..., "DT0003": ...}` (`3` đơn, `next = 4`) | `{"0912345678": ["DT0001", "DT0003"], "0987654321": ["DT0002"]}` |
| Tra cứu `0912345678` (chọn `1`, rồi `2`) | Không đổi | Không đổi |
| Tạo đơn lỗi `0987654321`, `"PARA x1, VITC x2, para x3"` | Không đổi (`next` vẫn là `4`) | Không đổi |
| Tạo đơn lỗi `0987654321`, `"AMOX 2"` | Không đổi (`next` vẫn là `4`) | Không đổi |
| Tạo đơn hợp lệ `0987 654 321`, `"AMOX x2"` -> `DT0004` | Thêm `"DT0004": ("0987654321", [("AMOX", 2)])` (`next = 5`) | `{"0912345678": ["DT0001", "DT0003"], "0987654321": ["DT0002", "DT0004"]}` |
| Hủy đơn `dt0001` | Xóa `"DT0001"` (còn `DT0002`, `DT0003`, `DT0004`) | `{"0912345678": ["DT0003"], "0987654321": ["DT0002", "DT0004"]}` |

## 4. Thời điểm tạo mã đơn; Big-O tra theo khách

- **Vì sao phải tạo mã đơn (`DTxxxx` và tăng `book["next"]`) SAU khi đã kiểm tra xong dữ liệu:**
  Nếu cấp mã và tăng `book["next"]` trước khi kiểm tra số điện thoại hoặc dòng thuốc, thì khi gặp đơn lỗi và ném `ValueError`, bộ đếm `book["next"]` đã bị tăng mất một số, làm **nhảy số/khuyết mã đơn** ở các đơn hợp lệ tiếp theo. Kiểm tra xong hết mới tăng `next` đảm bảo mã đơn luôn liên tục.
- **Big-O tra đơn theo khách (`orders_of`) so với duyệt list toàn bộ đơn:**
  - Gọi $N$ là tổng số đơn của cả chuỗi nhà thuốc và $k$ là số đơn của riêng khách cần tra.
  - **Duyệt list toàn bộ đơn:** tốn **$O(N)$** cho mỗi lần tra (phải quét tất cả $N$ đơn, nên `3.000` lần tra trên `30.000` đơn tốn $\approx 90$ triệu phép kiểm tra).
  - **Tra qua dict `by_phone`:** tra khóa `phone` trong `dict` tốn **$O(1)$ trung bình**, chỉ sao chép danh sách $k$ mã đơn của khách đó (tốn $O(k)$, với $k \ll N$), không phụ thuộc tổng số đơn $N$ của toàn chuỗi.
