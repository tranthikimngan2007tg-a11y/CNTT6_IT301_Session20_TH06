# Phân tích và thiết kế: tra bưu gửi VNPost

## 1. Input / Output

Quy ước chung:

- Số hiệu bưu gửi có dạng `EE` + 9 chữ số + `VN`, không phân biệt hoa thường; `check_code(text)` bỏ khoảng trắng hai đầu, viết hoa và kiểm tra đúng dạng. Sai dạng báo `ValueError("Số hiệu phải có dạng EE, 9 chữ số, VN")`; ví dụ `" ee100200301vn "` → `"EE100200301VN"`.
- `Tracker` giữ `codes` (list luôn xếp tăng dần) và `code_set` (set cùng nội dung); mọi thao tác nhận/phát cập nhật cả hai để bất biến `codes == sorted(code_set)` luôn đúng.
- Mọi lỗi nghiệp vụ được in theo mẫu `Lỗi: <thông báo>`; gặp lỗi chương trình không dừng mà quay lại menu chính. Các thao tác lỗi không làm thay đổi `codes` và `code_set`.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem bưu gửi trong kho | Lựa chọn menu `1` (str) | Mỗi số hiệu một dòng `<vị trí>. <số hiệu>`, vị trí đánh từ 0 theo thứ tự tăng dần của `codes` | Kho rỗng: không in dòng nào, trở lại menu. Số hiệu luôn xếp tăng dần nhờ `sorted` khi khởi tạo và chèn đúng vị trí khi nhận. Lựa chọn menu khác 1–6 hoặc không phải số: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |
| 2. Nhận bưu gửi | Lựa chọn menu `2`, rồi `Số hiệu` (str) | Chuẩn hóa số hiệu, chèn vào đúng vị trí trong `codes` và thêm vào `code_set`; in `Đã nhận <số hiệu viết hoa> ở vị trí <i>` (`i` là chỉ số 0-based sau khi chèn) | Sai định dạng: `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN`. Đã có trong kho: `Lỗi: Số hiệu đã có: <số hiệu viết hoa>`. Số hiệu nhỏ hơn mọi số hiệu → chèn vị trí 0; lớn hơn mọi số hiệu → chèn cuối list (`len` trước khi chèn), không lỗi chỉ số (Bẫy 2). Khi lỗi, `codes` và `code_set` giữ nguyên |
| 3. Phát xong bưu gửi | Lựa chọn menu `3`, rồi `Số hiệu` (str) | Chuẩn hóa số hiệu; bỏ khỏi cả `codes` và `code_set`; in `Đã phát <số hiệu viết hoa>` | Sai định dạng: `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN`. Không có trong kho: `Lỗi: Không có số hiệu: <số hiệu viết hoa>`. Sau khi phát, `codes == sorted(code_set)` (Bẫy 3) |
| 4. Kiểm tra hàng loạt | Lựa chọn menu `4`, rồi chuỗi nhiều số hiệu cách nhau bởi khoảng trắng hoặc dấu phẩy (str) | Tách thành các token, chuẩn hóa và kiểm tra bằng `has_list` (tìm nhị phân); in `Có <k>/<n> số hiệu trong kho` (k = số có, n = tổng số token; giữ thứ tự nhập). Nếu có số thiếu thì in thêm `Không có: <các số hiệu thiếu, viết hoa, cách nhau bởi ", ">` | Chuỗi rỗng / chỉ có khoảng trắng hoặc dấu phẩy: `Lỗi: Chưa nhập số hiệu nào`. Chỉ cần một token sai định dạng là cả lượt báo `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN`, không in kết quả (Bẫy 4). Số hiệu thiếu không có trong kho được liệt kê theo đúng thứ tự nhập |
| 5. Đo so sánh list và set | Lựa chọn menu `5` (str) | In bảng 3 dòng cho n = 100.000, 200.000, 400.000: tiêu đề `n \| list nhị phân (ms) \| set (ms) \| list (KB) \| set (KB)` và mỗi dòng `n \| <ms list> \| <ms set> \| <KB list> \| <KB set>`; mỗi n đo 20.000 lần tra cùng bộ truy vấn ngẫu nhiên (hạt giống 20), `timeit` cho thời gian, `sys.getsizeof` cho bộ nhớ | Không làm thay đổi kho đang quản lý. Bảng đo của máy tôi ở mục 4; list luôn tốn ít KB hơn set (Bẫy 5: 60.000 lần tra trên 300.000 số hiệu chạy dưới 2 giây) |
| 6. Thoát | Lựa chọn menu `6` (str) | In `Kho còn <n> bưu gửi. Tạm biệt!` (`n = len(codes)` hiện tại) rồi kết thúc chương trình | — |

### Các hàm/lớp nghiệp vụ trong `buu_gui.py`

| Hàm / phương thức | Đầu vào | Đầu ra / lỗi |
|---|---|---|
| `check_code(text)` | Chuỗi số hiệu | Chuỗi viết hoa đúng dạng `EE` + 9 chữ số + `VN`; sai → `ValueError("Số hiệu phải có dạng EE, 9 chữ số, VN")` |
| `Tracker(codes=())` | Iterable số hiệu (có thể rỗng) | `self.codes = sorted(codes)`, `self.code_set = set(self.codes)` |
| `Tracker.has_list(code)` | Số hiệu đã chuẩn hóa | `True` nếu có trong `codes` (tìm vị trí bằng `bisect_left` rồi so đúng một phần tử), ngược lại `False`; không dùng `in` trên list, không vòng lặp |
| `Tracker.has_set(code)` | Số hiệu đã chuẩn hóa | `True` nếu `code in self.code_set`, ngược lại `False` |
| `Tracker.add(text)` | Chuỗi số hiệu | `(code, index)` với `code` viết hoa và `index` là vị trí chèn 0-based; lỗi định dạng → `ValueError("Số hiệu phải có dạng EE, 9 chữ số, VN")`; trùng → `ValueError("Số hiệu đã có: <code>")` |
| `Tracker.deliver(text)` | Chuỗi số hiệu | `code` viết hoa sau khi xóa khỏi cả list và set; lỗi định dạng → `ValueError("Số hiệu phải có dạng EE, 9 chữ số, VN")`; không có → `ValueError("Không có số hiệu: <code>")` |
| `Tracker.batch(text)` | Chuỗi nhiều số hiệu | `(found, missing)` theo thứ tự nhập; rỗng → `ValueError("Chưa nhập số hiệu nào")`; token sai → `ValueError("Số hiệu phải có dạng EE, 9 chữ số, VN")` |
| `benchmark(sizes=(100000, 200000, 400000), queries=20000)` | Tuple kích thước, số truy vấn | List các bộ `(n, ms list nhị phân, ms set, KB list, KB set)`; hạt giống ngẫu nhiên 20 |

## 2. Luồng chương trình

### Luồng chính (`main.py`)

```
tracker = Tracker(make_codes())          # 8 số hiệu mẫu đã xếp
lặp mãi:
    show_menu()                          # in menu chính 1–6
    choice = nhập "Chọn chức năng (1-6): "
    nếu choice == "1":
        với mỗi (index, code) trong enumerate(tracker.codes):
            in "%d. %s" % (index, code)
    nếu choice == "2":
        thử: code, index = tracker.add(nhập "Số hiệu: ")
             in "Đã nhận %s ở vị trí %d" % (code, index)
        bắt ValueError: in "Lỗi: %s" % lỗi
    nếu choice == "3":
        thử: code = tracker.deliver(nhập "Số hiệu: ")
             in "Đã phát %s" % code
        bắt ValueError: in "Lỗi: %s" % lỗi
    nếu choice == "4":
        thử: found, missing = tracker.batch(nhập các số hiệu)
             in "Có %d/%d số hiệu trong kho" % (len(found), len(found) + len(missing))
             nếu missing khác rỗng: in "Không có: %s" % ", ".join(missing)
        bắt ValueError: in "Lỗi: %s" % lỗi
    nếu choice == "5":
        rows = benchmark()
        in tiêu đề "n | list nhị phân (ms) | set (ms) | list (KB) | set (KB)"
        với mỗi dòng trong rows: in "%d | %.1f | %.1f | %d | %d" % dòng
    nếu choice == "6":
        in "Kho còn %d bưu gửi. Tạm biệt!" % len(tracker.codes)
        thoát vòng lặp
    ngược lại: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6."
```

### Các thao tác trên `Tracker`

- `add(text)`: `code = check_code(text)` → nếu `code` đã có trong `code_set` báo `Số hiệu đã có: <code>` → `index = bisect_left(codes, code)` → `codes.insert(index, code)` → `code_set.add(code)` → trả `(code, index)`.
- `deliver(text)`: `code = check_code(text)` → nếu `code` không có trong `code_set` báo `Không có số hiệu: <code>` → `index = bisect_left(codes, code)` → `codes.pop(index)` → `code_set.remove(code)` → trả `code`.
- `batch(text)`: thay dấu phẩy bằng khoảng trắng rồi `split()`; nếu không có token báo `Chưa nhập số hiệu nào`; chuẩn hóa/kiểm tra **toàn bộ** token trước (`check_code`) để một token sai làm cả lượt báo lỗi; sau đó duyệt các token đã chuẩn hóa, dùng `has_list(code)` để chia thành `found`/`missing` theo thứ tự nhập.
- Mọi phương thức không gọi `input()`/`print()`; việc nhập/in do `main.py` đảm nhiệm. Sau mỗi thao tác thành công, `codes` luôn bằng `sorted(code_set)`.

## 3. has_list và deliver: giải thuật, chạy tay

### Giải thuật `has_list(code)`

1. `index = bisect_left(self.codes, code)`: tìm vị trí chèn đầu tiên để `codes` vẫn xếp tăng dần. Nếu `code` có trong list thì `index` là vị trí của nó; nếu không có thì `index` là vị trí sẽ chèn (có thể bằng `len(codes)`).
2. Nếu `index == len(self.codes)` → trả `False` ngay (mọi phần tử đều nhỏ hơn `code`; tránh truy cập quá chỉ số — Bẫy 1, 2).
3. Nếu `self.codes[index] == code` → trả `True`, ngược lại trả `False`. **Vị trí chèn không phải là "có"**: khi `code` không có trong list nhưng nhỏ hơn phần tử tại `index`, vẫn phải so sánh mới trả `False`.
4. Không dùng `in` trên list, không vòng lặp; chi phí O(log n) do `bisect_left` (C) thực hiện.

### Giải thuật `deliver(text)`

1. `code = check_code(text)`: bỏ khoảng trắng, viết hoa, kiểm tra đúng dạng; sai → `ValueError("Số hiệu phải có dạng EE, 9 chữ số, VN")`.
2. Nếu `code not in self.code_set` → `ValueError("Không có số hiệu: " + code)`; `codes` và `code_set` không đổi.
3. `index = bisect_left(self.codes, code)`: vì `code` chắc chắn có trong list nên `codes[index] == code`.
4. `self.codes.pop(index)`: xóa khỏi list, các phần tử sau dồn sang trái (O(n) trường hợp xấu nhất).
5. `self.code_set.remove(code)`: xóa khỏi set.
6. Trả `code`. Bất biến `codes == sorted(code_set)` được giữ nguyên.

### Chạy tay trên `make_codes()` (8 số hiệu, chỉ số 0–7)

Dữ liệu: `0: EE100200301VN, 1: EE100200315VN, 2: EE100200342VN, 3: EE100200388VN, 4: EE100200410VN, 5: EE100200457VN, 6: EE100200493VN, 7: EE100200520VN`.

**A. `has_list("EE100200388VN")` — số hiệu CÓ trong kho (kết quả `True`)**

| Bước | lo | hi | mid = (lo + hi) // 2 | `codes[mid]` | So sánh `codes[mid] < "EE100200388VN"` | Cập nhật |
|---:|---:|---:|---:|---|---|---|
| 1 | 0 | 8 | 4 | EE100200410VN | `410 < 388` sai | `hi = 4` |
| 2 | 0 | 4 | 2 | EE100200342VN | `342 < 388` đúng | `lo = 3` |
| 3 | 3 | 4 | 3 | EE100200388VN | `388 < 388` sai | `hi = 3` |
| 4 | 3 | 3 | — | — | `lo == hi`, dừng | `index = 3` |

`index = 3 < 8`, `codes[3] == "EE100200388VN"` → **True**.

**B. `has_list("EE100200999VN")` — số hiệu LỚN HƠN MỌI số hiệu (kết quả `False`)**

| Bước | lo | hi | mid | `codes[mid]` | So sánh `codes[mid] < "EE100200999VN"` | Cập nhật |
|---:|---:|---:|---:|---|---|---|
| 1 | 0 | 8 | 4 | EE100200410VN | `410 < 999` đúng | `lo = 5` |
| 2 | 5 | 8 | 6 | EE100200493VN | `493 < 999` đúng | `lo = 7` |
| 3 | 7 | 8 | 7 | EE100200520VN | `520 < 999` đúng | `lo = 8` |
| 4 | 8 | 8 | — | — | `lo == hi`, dừng | `index = 8` |

`index == len(codes) == 8` → **False** (không truy cập `codes[8]`, không lỗi chỉ số — Bẫy 2).

**C. `has_list("EE100200300VN")` — số hiệu nhỏ hơn mọi số hiệu nhưng KHÔNG có (kết quả `False`)**

`bisect_left` trả `index = 0` (vì `codes[0] = EE100200301VN > EE100200300VN`); `index < 8` nhưng `codes[0] != "EE100200300VN"` → **False**. Đây là Bẫy 1: vị trí chèn `0` không có nghĩa là số hiệu tồn tại.

**D. `deliver("ee100200315vn")` — số hiệu CÓ trong kho**

`check_code` → `"EE100200315VN"`; có trong `code_set`; `bisect_left`:

| Bước | lo | hi | mid | `codes[mid]` | So sánh `codes[mid] < "EE100200315VN"` | Cập nhật |
|---:|---:|---:|---:|---|---|---|
| 1 | 0 | 8 | 4 | EE100200410VN | `410 < 315` sai | `hi = 4` |
| 2 | 0 | 4 | 2 | EE100200342VN | `342 < 315` sai | `hi = 2` |
| 3 | 0 | 2 | 1 | EE100200315VN | `315 < 315` sai | `hi = 1` |
| 4 | 0 | 1 | — | — | dừng | `index = 1` |

`index = 1`, `codes[1] == "EE100200315VN"`; `codes.pop(1)` → list còn 7 phần tử `301, 342, 388, 410, 457, 493, 520`; `code_set.remove("EE100200315VN")` → set còn đúng 7 phần tử khớp list; trả `"EE100200315VN"`, in `Đã phát EE100200315VN`.

**E. `deliver("EE100200999VN")` — số hiệu LỚN HƠN MỌI số hiệu (không có trong kho)**

`check_code` hợp lệ → `"EE100200999VN"`; `"EE100200999VN" not in code_set` → báo `ValueError("Không có số hiệu: EE100200999VN")`; list và set giữ nguyên 8 phần tử. (Nếu số hiệu lớn nhất có thật là `EE100200520VN`, `bisect_left` trả `index = 7`; `codes.pop(7)` xóa phần tử cuối, `code_set.remove` xóa tương ứng, hai cấu trúc vẫn khớp.)

## 4. Số đo và Big-O

Phiên bản Python, máy đo:

- Python **3.14.6** (`tags/v3.14.6:c63aec6, Jun 10 2026, 10:26:10`) `[MSC v.1944 64 bit (AMD64)]`, chạy trên Windows 11 (10.0.26300), CPU Intel Core 7 240H, RAM 15,7 GB.
- `benchmark()` dùng `random.Random(20)` sinh số hiệu và cùng một danh sách 20.000 truy vấn ngẫu nhiên cho mọi n; mỗi cách đo bằng `timeit.repeat(..., number=1, repeat=3)` lấy lần nhanh nhất rồi đổi ra mili giây; bộ nhớ là `sys.getsizeof(codes) / 1024` và `sys.getsizeof(code_set) / 1024` làm tròn (chỉ tính bảng của list/set, chưa tính các đối tượng chuỗi dùng chung).

Bảng số đo một lần chạy `python main.py` (chức năng 5) trên máy trên:

| n | list nhị phân (ms) | set (ms) | list (KB) | set (KB) |
|---:|---:|---:|---:|---:|
| 100000 | 16.9 | 2.5 | 781 | 4096 |
| 200000 | 21.7 | 2.4 | 1563 | 8192 |
| 400000 | 28.1 | 3.3 | 3125 | 16384 |

Nhận xét số đo: thời gian có dao động nhỏ giữa các lần chạy (các lần khác trong khoảng 11–19 ms cho list và 1,3–3,3 ms cho set ở n = 100.000), nhưng xu hướng ổn định: set tra nhanh hơn list nhị phân khoảng 6–10 lần; list tốn bộ nhớ ít hơn set khoảng 4–5 lần (100.000: 781 KB so với 4.096 KB; 400.000: 3.125 KB so với 16.384 KB). Kích thước bộ nhớ không đổi giữa các lần chạy. Bộ kiểm tra `check_big_bench` (60.000 lần tra trên 300.000 số hiệu) cũng chạy xong dưới giới hạn 2 giây.

### Big-O

| Thao tác | List xếp sẵn + tìm nhị phân | Set |
|---|---|---|
| Tra một số hiệu (`has_list` / `has_set`) | O(log n) (bisect_left) + O(1) so sánh; không vòng lặp | O(1) trung bình, O(n) trường hợp xấu nhất (đụng độ băm) |
| Nhận bưu gửi (`add`) | `bisect_left` O(log n) + `list.insert` O(n) dịch phần tử → **O(n)** | `set.add` O(1) trung bình, O(n) xấu nhất. `Tracker` làm cả hai nên chi phí O(n) do list |
| Phát xong (`deliver`) | `bisect_left` O(log n) + `list.pop` O(n) dồn phần tử → **O(n)** | `set.remove` O(1) trung bình, O(n) xấu nhất. `Tracker` làm cả hai nên chi phí O(n) do list |
| Kiểm tra hàng loạt m số hiệu (`batch`) | m lần `has_list` → O(m log n) | Nếu dùng `has_set`: O(m) trung bình; đề yêu cầu `batch` dùng `has_list` nên dùng O(m log n) |
| Xem kho theo thứ tự | Duyệt `codes` đã xếp: O(n) | Set không có thứ tự; muốn in phải `sorted(code_set)` O(n log n) |
| Tìm số hiệu kế tiếp / truy vấn theo khoảng | `bisect_left` O(log n) | Không hỗ trợ trực tiếp, phải duyệt hoặc sắp xếp lại O(n) / O(n log n) |
| Bộ nhớ bảng | ~8n byte + overhead (đo được 781 KB / 1.563 KB / 3.125 KB) | Bảng băm lớn hơn nhiều (4.096 KB / 8.192 KB / 16.384 KB), khoảng 4–5 lần list |

Ghi chú: `Tracker` giữ đồng thời cả hai nên tổng bộ nhớ xấp xỉ tổng bảng list + bảng set (các chuỗi số hiệu được cả hai tham chiếu chung, không nhân đôi chuỗi). Nếu có thể bỏ một cấu trúc, list tiết kiệm bộ nhớ hơn nhưng chậm hơn khi tra; set tra nhanh hơn nhưng tốn bộ nhớ và mất thứ tự.

## 5. Chọn list hay set

**Khi nên chọn list xếp sẵn dù chậm hơn set:**

1. **Cần thứ tự tăng dần:** xem kho, in báo cáo, bàn giao ca, xuất danh sách bưu gửi theo thứ tự số hiệu. List đã xếp sẵn cho duyệt O(n); set phải `sorted()` mỗi lần O(n log n) hoặc không có thứ tự.
2. **Cần tìm số hiệu kế tiếp / truy vấn theo khoảng:** ví dụ tìm bưu gửi kế tiếp cần phát sau một số hiệu, liệt kê các số hiệu trong một dải `EE...`. `bisect_left` trên list làm được O(log n); set không hỗ trợ thứ tự.
3. **Tiết kiệm bộ nhớ:** bảng đo cho thấy list chỉ tốn khoảng 1/4–1/5 bộ nhớ bảng của set (3.125 KB so với 16.384 KB ở 400.000 phần tử), phù hợp máy cấu hình thấp, kho rất lớn hoặc chạy trên thiết bị nhúng.
4. **Dữ liệu nhỏ, ít thay đổi:** tra nhị phân O(log n) đã rất nhanh (20.000 lần tra trên 400.000 số hiệu chỉ ~28 ms), không cần tối ưu thêm; chi phí nhận/phát O(n) không đáng kể khi kho nhỏ.
5. **Cần kết quả tất định, dễ kiểm tra:** list là cấu trúc đơn giản, không phụ thuộc hàm băm, dễ in/sao lưu/so sánh.

**Khi set thắng:** tra cứu rất nhiều, ngẫu nhiên, không cần thứ tự; nhận/phát liên tục với khối lượng lớn (O(1) trung bình thay vì O(n) do `insert`/`pop` của list); bộ nhớ dư giả.

**Đề xuất cho bưu cục:**

- Với quy mô một bưu cục (vài nghìn đến vài chục nghìn bưu gửi), nên **chọn list xếp sẵn + tìm kiếm nhị phân** làm cấu trúc chính: tra cứu đủ nhanh (20.000 lần tra dưới 30 ms ngay cả với 400.000 số hiệu), tiết kiệm bộ nhớ 4–5 lần, đáp ứng tự nhiên việc in kho theo thứ tự và tìm số hiệu kế tiếp.
- Nếu bưu cục đông, cần tra cứu tức thời rất nhiều lần và máy còn RAM, **giữ cả hai như `Tracker`**: list là bản có thứ tự (in kho, tìm kế tiếp), set là chỉ mục tra nhanh; mọi thao tác nhận/phát cập nhật cả hai để luôn khớp. Đánh đổi là tốn thêm bộ nhớ bảng của set (khoảng 4–5 lần bảng list) và thao tác nhận/phát vẫn O(n) vì phải cập nhật list.
- Với hệ thống tổng kho hàng triệu bưu gửi, tra cứu đồng thời rất lớn và không thường xuyên cần thứ tự hiển thị, **dùng set (hoặc cấu trúc băm) làm chỉ mục chính**, chỉ sắp xếp list khi xuất báo cáo định kỳ.
