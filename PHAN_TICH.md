# Phân tích và thiết kế: sơ đồ ghế CGV

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem sơ đồ (`render`, `free_count`) | `hall: list[list[str]]` | 5 dòng `A  . . X X . . . . . .` … `E  X . . . . . . . . .`, dòng cuối `   ======MÀN HÌNH=====`; kèm `Còn trống 44/50 ghế` | — (phòng luôn có ít nhất 1 ô nên không có bẫy) |
| 2. Đặt ghế (`book`) | `hall`, `text: str` (`"C5"`, `" a5 "`) | Ô đổi thành `"X"`; trả tên chuẩn `"A5"`; menu in `Đã đặt ghế A5.` | Sai dạng (`5B`, `C`, `CC5`, `C-1`, rỗng): `Ghế không hợp lệ`; ngoài phòng (`F1`, `A11`, `A0`): `Ghế ngoài phòng chiếu`; đã đặt: `Ghế A5 đã có người đặt` |
| 3. Hủy ghế (`cancel`) | `hall`, `text: str` | Ô đổi lại `"."`; trả tên chuẩn `"C6"`; menu in `Đã hủy ghế C6.` | Hai bẫy của `parse_seat` như trên; ghế đang trống: `Ghế C6 chưa được đặt` |
| 4. Tìm ghế liền nhau (`find_block`) | `hall`, `k: int` | `("A5", "A7")` → menu in `Gợi ý: A5 đến A7` | Không đủ chỗ: trả `None` → `Không còn đủ ghế liền nhau.`; menu chặn `k` ngoài 1–10: `Số người phải là số nguyên từ 1 đến 10` |
| Tạo phòng (`make_hall`) | `rows, cols: int` | Ma trận `rows × cols` toàn `"."`, **mỗi hàng là một list riêng** | Không đúng kiểu `int` (`2.0`, `"5"`, `True`) hoặc ngoài `1..26` / `1..30`: `Kích thước phòng không hợp lệ` |
| Đọc tên ghế (`parse_seat`) | `hall`, `text: str` | Bộ chỉ số 0-based: `" c5 "` → `(2, 4)`, `"A10"` → `(0, 9)`, `"E1"` → `(4, 0)` | `Ghế không hợp lệ`; `Ghế ngoài phòng chiếu` |
| Đếm ghế (`free_count`) | `hall` | `(số ghế trống, tổng số ghế)`, phòng mẫu `(44, 50)` | — |
| Menu chính | chuỗi `1`–`5` | `5` in `Chúc quý khách xem phim vui vẻ!` rồi thoát | Khác `1`–`5`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

Mọi `ValueError` của hàm nghiệp vụ được `main` in thành `Lỗi: <thông báo>` và vòng lặp tiếp tục, không dừng
chương trình. Tên ghế luôn được in ở dạng chuẩn (`strip` + `upper`) nên gõ `a5` vẫn báo `Đã đặt ghế A5.`

Thứ tự kiểm tra trong `book`/`cancel` là **đọc tên trước, kiểm tra ô sau** (`parse_seat` → xét `"X"`/`"."` → gán),
nên một ghế ngoài phòng không bao giờ bị báo nhầm là "đã có người đặt": `F1` và `B11` đều ra
`Lỗi: Ghế ngoài phòng chiếu`.

## 2. Luồng chương trình

```plaintext
hall = make_sample_hall()                 # 5 hàng × 10 ghế, đặt sẵn A3 A4 C5 C6 C7 E1
lặp mãi:
    in menu chính (1–5)
    đọc lựa chọn
    1 → in render(hall)
        (trống, tổng) = free_count(hall); in "Còn trống <trống>/<tổng> ghế"
    2 → đọc ghế → book(hall, ghế) → in "Đã đặt ghế <GHẾ>."
        ValueError → in "Lỗi: <thông báo>"
    3 → đọc ghế → cancel(hall, ghế) → in "Đã hủy ghế <GHẾ>."
        ValueError → in "Lỗi: <thông báo>"
    4 → đọc số người
        nếu không phải chuỗi chữ số ASCII thuộc 1..10:
            in "Lỗi: Số người phải là số nguyên từ 1 đến 10"; quay lại đầu vòng lặp
        khối = find_block(hall, số người)
        nếu khối là None: in "Không còn đủ ghế liền nhau."
        ngược lại:        in "Gợi ý: <ghế đầu> đến <ghế cuối>"
    5 → in "Chúc quý khách xem phim vui vẻ!"; thoát
    khác → in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

Ba tầng trách nhiệm:

- `ghe_cgv.py` chỉ lo nghiệp vụ trên `hall`: báo lỗi bằng `ValueError`, hoặc trả `None` khi không có khối ghế.
- `main.py` lo nhập/xuất: chuẩn hóa chuỗi, bắt `ValueError`, in `Lỗi: …`.
- Riêng chức năng 4, `main` kiểm tra `k` **trước khi** gọi `find_block` (bẫy 5); nhờ vậy `find_block` không cần
  kiểm tra `k` và không bao giờ in gì. Điều kiện là `num_text.isascii() and num_text.isdigit()` rồi mới so
  `1 <= int(num_text) <= 10`: `isdigit` một mình sẽ nhận cả chữ số Unicode như `"５"`.

## 3. Sơ đồ tham chiếu; kiểm chứng bằng `is`

`hall` là list ngoài chứa các **tham chiếu** tới list hàng. Toán tử `*` trên list chỉ **sao chép tham chiếu**,
không sao chép list con, nên hai cách tạo phòng khác nhau hoàn toàn về mặt tham chiếu:

```plaintext
Sai — [["."] * C] * R
  hall ──► [ r0, r1, r2 ]            # list ngoài: R tham chiếu
              │    │    │
              └────┴────┴──► [ ".", ".", ".", ... ]   # CÙNG một list hàng

Đúng — [["."] * C for _ in range(R)]
  hall ──► [ r0, r1, r2 ]
              │    │    └──► [ ".", ".", ".", ... ]   # hàng C
              │    └───────► [ ".", ".", ".", ... ]   # hàng B
              └────────────► [ ".", ".", ".", ... ]   # hàng A
```

Kiểm chứng bằng `is` (chạy thật trên máy):

```plaintext
>>> bad  = [["."] * 4] * 3
>>> good = [["."] * 4 for _ in range(3)]
>>> bad[0] is bad[1], bad[0] is bad[1] is bad[2]
(True, True)
>>> good[0] is good[1], id(good[0]) == id(good[1])
(False, False)
>>> bad == good
True
```

Dòng cuối là cái bẫy: `==` chỉ so **giá trị** nên hai phòng "bằng nhau" dù một cái dùng chung hàng. Chỉ `is`
(mới so **danh tính** đối tượng) phân biệt được. Vì vậy `kiem_tra.py` kiểm tra cả hai mặt: `hall == [["."] * 4] * 3`
(đúng giá trị) **và** `hall[0] is not hall[1]` (không dùng chung list).

Hậu quả nếu dùng chung hàng — đặt một ghế ở hàng A:

```plaintext
>>> bad[0][1] = "X"
>>> bad
[['.', 'X', '.', '.'], ['.', 'X', '.', '.'], ['.', 'X', '.', '.']]   # X hiện ở cả 3 hàng

>>> good[0][1] = "X"; good
[['.', 'X', '.', '.'], ['.', '.', '.', '.'], ['.', '.', '.', '.']]   # chỉ hàng A đổi
```

Với một phòng sạch 5 × 10 bị dùng chung hàng, `book(hall, "A1")` làm **cả 5 hàng** cùng có `X`: `render` vẽ 5
dòng y hệt nhau, `free_count` trả `45` thay vì `49`, `find_block` "tìm thấy" cùng một khối trên mọi hàng, và
đặt/hủy ở hàng nào cũng ảnh hưởng hàng khác. Với `make_sample_hall` thì 6 ghế đặt sẵn dồn hết vào một hàng, sơ đồ
mất hẳn ý nghĩa từng hàng. `make_hall` vì thế dùng list comprehension `[["."] * cols for _ in range(rows)]`:
biểu thức trong được **đánh giá lại `rows` lần**, sinh ra `rows` list độc lập.

Ngược lại, phép nhân ở **trong** `["."] * cols` là **an toàn**: `cols` ô cùng trỏ tới chuỗi `"."`, nhưng chuỗi
bất biến (immutable) nên `row[c] = "X"` chỉ thay tham chiếu ở ô `c`, không sửa chuỗi dùng chung. Chỉ phép nhân ở
**list ngoài** mới gây chia sẻ hàng.

## 4. Công thức chỉ số và Big-O

Tên ghế ↔ chỉ số 0-based, với `R` hàng và `C` ghế mỗi hàng:

```plaintext
r = ord(chữ hàng) − ord("A")      c = int(phần số) − 1        # "C5" → (2, 4)
chữ hàng = chr(65 + r)            số ghế = c + 1              # (2, 4) → "C5"
hợp lệ khi 0 ≤ r < R và 0 ≤ c < C
```

Vì hàng và cột đều được kiểm tra **cả hai phía**, `A0` (thành `c = −1`) và `A11`/`F1` đều bị chặn. Truy cập
`hall[r][c]` là hai lần chỉ số list, mỗi lần O(1) — Python lưu mảng con trỏ liên tiếp nên không phải duyệt.
Tên hàng chỉ một chữ cái ASCII, khớp với giới hạn `R ≤ 26`.

| Thao tác | Big-O theo R, C | Lý do |
|---|---|---|
| `make_hall(R, C)` | O(R·C) | tạo `R` list hàng, mỗi hàng `C` ô |
| `render(hall)` | O(R·C) | ghép `R` dòng × `C` ô; dòng màn hình thêm O(C) |
| `parse_seat(hall, text)` | O(L) → O(1) với L là độ dài tên ghế (thực tế ≤ 3) | `strip`/`upper`/`isdigit` một lượt trên chuỗi, hai phép tính chỉ số |
| `book`, `cancel` | O(1) | `parse_seat` O(1) với tên ghế ngắn + so một ô + gán một ô, không dịch phần tử |
| `free_count(hall)` | O(R·C) | duyệt mọi ô đúng một lần |
| `find_block(hall, k)` | Xấu nhất O(R·C); tốt nhất O(k) | quét từng hàng một lượt, trả ngay khi đủ `k`; không có khối thì quét hết |
| Một lượt menu | O(R·C) | mỗi lựa chọn chỉ gọi một phép O(R·C) (1, 4) hoặc O(1) (2, 3) |

Bộ nhớ: `hall` chiếm O(R·C); `free_count` và `find_block` chỉ dùng vài biến đếm nên O(1) phụ; `render` tốn
O(R·C) cho chuỗi kết quả.

Đo trên phòng lớn nhất 26 × 30 = 780 ô, đặt `X` ở mọi cột chẵn để **không** có 2 ghế liền nhau (buộc quét hết):
2000 lần `find_block(hall, 2)` ≈ 1,56 triệu lượt xét ô, chạy **~127 ms** (giới hạn của `kiem_tra.py` là 2 giây);
`free_count` cùng phòng ~0,02 ms.

Đã kiểm chứng bằng `python kiem_tra.py`: **6/6 mục đạt**, gồm tạo phòng (mỗi hàng một list riêng), đọc tên ghế,
đặt/hủy/đếm, tìm khối ghế, phòng 26 × 30 và chạy thử `main.py` với chuỗi thao tác mẫu.
