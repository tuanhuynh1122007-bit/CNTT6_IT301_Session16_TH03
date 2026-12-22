# Phân tích và thiết kế: lịch suất chiếu Galaxy

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Menu chính | Lựa chọn `"1"`–`"4"` (`str`, tự `strip()`) | Điều hướng đúng chức năng; `"4"` -> `Tạm biệt!` rồi thoát | Nhập ngoài `"1"`–`"4"` (`"x"`) -> `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` (không dừng) |
| `1. Xem suất chiếu` | Menu phụ `"1"` (theo giờ chiếu) hoặc `"2"` (theo ghế trống) | Danh sách `<MÃ> \| <HH:MM> \| <Tên phim> \| <k ghế trống / Hết vé>` và dòng `(xếp xong sau <k> lượt)` | **Bẫy 1 (cùng khóa):** `S1` và `S5` cùng `42` ghế -> `S1` đứng trước; **Bẫy 2:** đã xếp chạy `1` lượt, lệch 1 cặp kề chạy `2` lượt; **Bẫy 5:** xếp bản chép không sửa lịch gốc; **menu phụ sai (`"3"`):** `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.` |
| `2. Thêm suất chiếu` | `Mã suất` (`str`, không phân biệt hoa thường), `Tên phim` (`str`), `Giờ chiếu` (`HH:MM`), `Số ghế trống` (`0..200`) | Chuẩn hóa hoa mã suất, thêm vào cuối `shows`, in `Đã thêm suất <MÃ>` | **Bẫy 3 (giờ sai):** `07:59`, `24:00`, `9:15`, `09:60`, `09-15`, chữ -> `Lỗi: Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59`; mã trống/trùng -> `Lỗi: Mã suất trống hoặc đã có: <MÃ>`; phim trống -> `Lỗi: Tên phim không được để trống`; ghế ngoài `0..200` -> `Lỗi: Số ghế phải là số nguyên từ 0 đến 200` |
| `3. Đặt vé` | `Mã suất` (`str`, chữ thường được) và `Số vé` (`1..10`) | Trừ `qty` ghế, in `Đặt vé thành công. Còn <còn lại> ghế` | **Bẫy 4:** sai mã -> `Lỗi: Không có suất <MÃ>`; ngoài `1..10` (`0`, `11`, chữ) -> `Lỗi: Số vé phải từ 1 đến 10`; vượt số ghế trống / hết vé -> `Lỗi: Suất <MÃ> chỉ còn <k> ghế` (lỗi không đổi số ghế) |

## 2. Luồng chương trình (cả menu phụ)

```text
KHỞI TẠO shows = make_shows()   # 5 suất S1..S5 theo thứ tự nhập

LẶP VÔ HẠN:
    HIỂN THỊ show_menu()
    ĐỌC choice = input().strip()   # EOFError -> THOÁT

    THỬ:
        - "1": IN "1. Theo giờ chiếu", "2. Theo ghế trống"
               ĐỌC sub_choice:
                 Nếu không thuộc {"1", "2"} -> IN "Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2."
                 Ngược lại -> mode = ("gio" hoặc "ghe")
                              rows, passes = sort_shows(shows, mode)
                              In từng suất (0 ghế in "Hết vé", >0 in f"{seats} ghế trống")
                              IN f"(xếp xong sau {passes} lượt)"
        - "2": ĐỌC code, film, time_text, seats_text
               added = add_show(shows, code, film, time_text, seats_text)
               IN f"Đã thêm suất {added}"
        - "3": ĐỌC code, qty_text
               rem = book(shows, code, qty_text)
               IN f"Đặt vé thành công. Còn {rem} ghế"
        - "4": IN "Tạm biệt!" rồi THOÁT
        - Khác: IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
    NẾU ValueError err:
        IN f"Lỗi: {err}"
```

## 3. Hàm so sánh cho hai cách xếp

Mỗi suất là `[code, film, time_str, seats]`. Quy ước "suất `a` đứng trước suất `b`" khi khóa ưu tiên của `a` nhỏ hơn `b`:
- **Mode `"gio"` (giờ chiếu sớm trước, cùng giờ xếp mã nhỏ hơn trước):**
  $$\text{key}_{\text{gio}}(s) = (s[2],\ s[0]) \quad \text{— `a` đứng trước `b` nếu `(a[2], a[0]) < (b[2], b[0])`}$$
  *(Vì giờ đã chuẩn hóa `HH:MM` đủ 2 chữ số nên so sánh chuỗi tăng dần khớp chính xác thời gian từ `08:00` đến `23:59`.)*
- **Mode `"ghe"` (ghế trống nhiều trước — giảm dần, cùng số ghế xếp mã nhỏ hơn trước):**
  $$\text{key}_{\text{ghe}}(s) = (-s[3],\ s[0]) \quad \text{— `a` đứng trước `b` nếu `(-a[3], a[0]) < (-b[3], b[0])`}$$
  *(Dùng `-s[3]` đảo chiều so sánh số ghế trống từ lớn đến nhỏ trong khi vẫn giữ tiêu chí phụ `s[0]` tăng dần: `S1` đứng trước `S5` khi cùng `42` ghế.)*

## 4. Bubble sort có cờ: giải thuật, lưu đồ, chạy tay

### Giải thuật `sort_shows(shows, mode)` từng bước
1. Tạo bản sao `copied = [s[:] for s in shows]` để giữ nguyên `shows` gốc; đặt `n = len(copied)`. Nếu `n <= 1`, trả về `(copied, 0)`.
2. Đặt `passes = 0`. Lặp `i` từ `0` đến `n - 2`:
   - Đặt `swapped = False`.
   - Duyệt `j` từ `0` đến `n - 2 - i`: nếu `_show_key(copied[j + 1], mode) < _show_key(copied[j], mode)` thì hoán đổi `copied[j]` với `copied[j + 1]` và bật `swapped = True`.
   - Tăng `passes += 1`.
   - Nếu `not swapped`: thoát vòng lặp sớm (`break`).
3. Trả về `(copied, passes)`.

### Lưu đồ thuật toán

```mermaid
flowchart TD
    A["copy shows -> copied, n = len, passes = 0, i = 0"] --> B{"n <= 1?"}
    B -- Có --> Z["Trả về (copied, 0)"]
    B -- Không --> C{"i < n - 1?"}
    C -- Không --> R["Trả về (copied, passes)"]
    C -- Có --> D["swapped = False; duyệt j = 0..n-2-i"]
    D --> E["Nếu copied[j+1] đứng trước copied[j]: hoán đổi & swapped = True"]
    E --> F["passes += 1"]
    F --> G{"swapped == False?"}
    G -- Có --> R
    G -- Không --> H["i += 1"]
    H --> C
```

### Chạy tay xếp theo giờ (`mode = "gio"`) trên 5 suất mẫu

Ban đầu: `[S1(19:30), S2(09:15), S3(14:00), S4(10:45), S5(21:50)]`

| Lượt | Danh sách sau lượt (mã và giờ) | Cờ `swapped` | Ghi chú |
|---|---|---|---|
| **Lượt 1** (`j = 0..3`) | `[S2(09:15), S3(14:00), S4(10:45), S1(19:30), S5(21:50)]` | **`True`** | `S1` đẩy từ đầu xuống trước `S5` |
| **Lượt 2** (`j = 0..2`) | `[S2(09:15), S4(10:45), S3(14:00), S1(19:30), S5(21:50)]` | **`True`** | Đổi chỗ `S3(14:00)` và `S4(10:45)` |
| **Lượt 3** (`j = 0..1`) | `[S2(09:15), S4(10:45), S3(14:00), S1(19:30), S5(21:50)]` | **`False`** | Không còn cặp nào đổi chỗ -> dừng sớm (`passes = 3`) |

**Vì sao lượt cuối không đổi chỗ mà vẫn phải chạy?**
- Bubble sort dùng cờ dừng sớm **chỉ biết danh sách đã xếp xong khi đi qua trọn một lượt mà không phát sinh bất kỳ lần đổi chỗ nào (`swapped == False`)**. Ở cuối lượt 2, thuật toán mới biết vừa có phép đổi chỗ xảy ra (`swapped == True`), nên chưa thể khẳng định thứ tự đã hoàn chỉnh cho tới khi chạy thêm lượt 3 kiểm chứng xong toàn bộ các cặp còn lại. Tương tự, với danh sách đã xếp sẵn ngay từ đầu, thuật toán vẫn phải chạy `1` lượt để kiểm tra trước khi dừng.
