# Phân tích và thiết kế: sổ tour Vietravel

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lịch | không | mỗi tour: `<ngày> \| <mã> \| còn <k> chỗ` | sổ rỗng: không in dòng nào |
| 2. Thêm tour | ngày (str), mã (str), số chỗ (str → int) | `Đã thêm <mã>` | theo thứ tự: `Mã tour phải có dạng VT và 4 chữ số`, `Mã tour đã có: <mã>`, `Ngày phải có dạng YYYY-MM-DD`, `Số chỗ phải là số nguyên từ 1 đến 60` |
| 3. Đặt chỗ | mã (str), số chỗ (str → int) | `Đặt xong, tour còn <k> chỗ` | lỗi mã, lỗi số chỗ, `Không có tour: <mã>`, `Tour <mã> chỉ còn <k> chỗ` |
| 4. Tìm tour gần nhất | ngày (str), số chỗ (str → int) | `Tour gần nhất: <mã> ngày <ngày> (còn <k> chỗ)` | tour hết chỗ bị bỏ qua; sau ngày cuối hoặc không tour nào đủ chỗ: `Không có tour phù hợp` |
| 5. Đếm tour | từ ngày (str), đến ngày (str) | `Có <k> tour` | lỗi ngày; `Khoảng ngày không hợp lệ: <từ> - <đến>` |
| 6. Đo | không | bảng `n \| bản cũ (ms) \| bản mới (ms)` | đặt tour đã hết chỗ: bỏ qua lỗi, vẫn đo tiếp |
| 7. Thoát | không | `Tạm biệt!` | |
| Menu sai | chuỗi khác 1–7 | | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 7.` |

Lỗi dữ liệu ở chức năng 2–5 được in sau `Lỗi: ` và chương trình quay lại menu.

## 2. Luồng chương trình

```
book = TourBook(make_rows())
lặp:
    in menu, đọc lựa chọn
    nếu là 7: thoát vòng lặp
    nếu không thuộc 1..6: báo không hợp lệ, lặp tiếp
    thử:
        nhập dữ liệu của chức năng, gọi hàm của book, in kết quả
    nếu ValueError: in "Lỗi: <thông báo>"
in "Tạm biệt!"
```

Ctrl+C hoặc hết dữ liệu nhập cũng thoát êm. Hàm nghiệp vụ trong `so_tour.py` không gọi `input()`, `print()`.

## 3. Bản cũ: số bước từng thao tác

n là số tour.

| Thao tác | Số bước (trường hợp xấu nhất) | Big-O |
|---|---|---|
| Khởi tạo | sắp xếp n dòng | O(n log n) |
| `add` | duyệt n dòng tìm mã trùng, rồi `sort()` lại (list gần như đã xếp) | O(n) |
| `book` | duyệt tới n dòng tìm mã | O(n) |
| `next_tour` | duyệt từ đầu tới tour thỏa, tối đa n dòng | O(n) |
| `count_between` | luôn duyệt đủ n dòng | O(n) |
| `listing` | n dòng | O(n) |

## 4. Bản mới: cấu trúc lưu, giải thuật, Big-O

Cấu trúc lưu:

- `keys`: list các cặp `(ngày, mã)` luôn tăng dần.
- `seats`: từ điển `mã -> số chỗ còn`.

Số chỗ không nằm trong `keys`, nên đặt chỗ chỉ sửa từ điển, không phải tìm hay xếp lại list.

| Thao tác | Giải thuật | Big-O |
|---|---|---|
| Khởi tạo | sắp xếp `keys`, dựng `seats` | O(n log n) |
| `add` | tra trùng mã trong `seats`, `insort` vào `keys` | tra O(1), tìm vị trí O(log n), chèn O(n) |
| `book` | tra và sửa `seats` | O(1) trung bình |
| `next_tour` | `bisect_left(keys, (ngày,))`, rồi đi tiếp tới tour đủ chỗ | O(log n + m), m là số tour phải đi qua |
| `count_between` | `bisect_right(keys, (end, "~")) - bisect_left(keys, (start,))` | O(log n) |
| `listing` | ghép `keys` với `seats` | O(n) |

**Khi nào `next_tour` phải đi qua nhiều tour?** Khi từ ngày cần tìm có nhiều tour liên tiếp không đủ chỗ (ví dụ mùa Tết gần như kín chỗ, hoặc cần nhiều chỗ hơn mọi tour). Xấu nhất m = n, tức O(n). Kết quả vẫn đúng vì mọi tour đứng trước vị trí bắt đầu đều khởi hành trước ngày cần tìm, còn từ đó trở đi ta xét lần lượt theo (ngày, mã) và trả tour đầu tiên đủ chỗ. Code đi theo chỉ số, không cắt `keys[start:]` để tránh sao chép O(n).

## 5. Vì sao cùng kết quả, cùng lỗi

- Dùng chung `check_code`, `check_date`, `check_seats` nên chuỗi được chuẩn hóa và báo lỗi giống nhau.
- Thứ tự kiểm tra giữ nguyên. `add`: mã, trùng mã, ngày, số chỗ. `book`: mã, số chỗ, có tour, đủ chỗ. `next_tour`: ngày, số chỗ. `count_between`: hai ngày, rồi khoảng.
- Thứ tự cùng ngày: bản cũ xếp `[ngày, mã, chỗ]`, bản mới xếp `(ngày, mã)`. Mã không trùng nhau nên số chỗ không ảnh hưởng tới thứ tự.
- `(ngày,)` đứng trước mọi `(ngày, mã)`; `(ngày, "~")` đứng sau mọi mã bắt đầu bằng `VT`. Vì vậy đếm được cả hai đầu.
- Ngày dạng `YYYY-MM-DD` có độ dài cố định nên so sánh chuỗi đúng theo thời gian.
- Đã kiểm bằng 60 chuỗi thao tác ngẫu nhiên trong `kiem_tra.py`.

## 6. Số đo

Phiên bản Python, máy đo: Python 3.13.18, máy ảo Linux, Intel Xeon 2.10 GHz, 2 nhân, RAM 7,8 GB. 300 lượt, hạt giống 20.

| n | bản cũ (ms) | bản mới (ms) |
|---|---|---|
| 2500 | 55.2 | 1.3 |
| 5000 | 121.2 | 1.5 |
| 10000 | 434.0 | 1.7 |

Bản cũ tăng theo n (mỗi lượt duyệt cả list); bản mới gần như không đổi. Số đo thay đổi theo máy và lần chạy.

## 7. Nghiên cứu mở rộng: danh sách chia khối (nguồn đã đọc)

`insort` tìm vị trí trong O(log n) nhưng phải dịch các phần tử phía sau, nên chèn là O(n).

`nghien_cuu.py` lưu dữ liệu thành nhiều khối đã sắp xếp, kèm list `maxes` (phần tử lớn nhất mỗi khối). Chèn: tìm khối bằng nhị phân trên `maxes`, `insort` trong khối đó, khối dài quá 2 × load thì tách đôi (load = 1000). Mỗi lần chèn chỉ dịch tối đa khoảng 2 × load phần tử, cộng O(số khối) khi phải tách.

| Số phần tử chèn | insort (ms) | chia khối (ms) |
|---|---|---|
| 50000 | 124.0 | 26.1 |
| 200000 | 1982.1 | 151.9 |

Nhận xét: n tăng 4 lần thì `insort` tăng khoảng 16 lần (tổng thời gian O(n²)), còn chia khối tăng khoảng 6 lần.

So với `SortedList`: bản tự cài chưa có xóa, gộp khối khi khối quá nhỏ, và cây chỉ số để truy cập theo vị trí. Vì thế chưa thay được `keys` trong `TourBook`, nơi `count_between` cần vị trí.

Nguồn đã đọc:

- Grant Jenks, *Implementation Details*: https://grantjenks.com/docs/sortedcontainers/implementation.html
- Grant Jenks, *Performance at Scale*: https://grantjenks.com/docs/sortedcontainers/performance-scale.html
