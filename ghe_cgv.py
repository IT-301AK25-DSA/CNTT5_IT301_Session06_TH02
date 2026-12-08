"""Nghiệp vụ sơ đồ ghế một phòng chiếu CGV Vincom Bà Triệu.

Phòng chiếu là list các hàng; mỗi hàng là list các ô "." (trống) hoặc "X" (đã đặt). Hàng đặt tên A, B, C...; ghế đánh số từ 1.
"""

BOOKED = ["A3", "A4", "C5", "C6", "C7", "E1"]


def make_hall(rows, cols):
    """Phòng chiếu rows hàng, cols ghế mỗi hàng, mọi ghế trống; mỗi hàng là một list riêng.
    rows từ 1 đến 26, cols từ 1 đến 30, sai báo ValueError("Kích thước phòng không hợp lệ")."""
    if(type(rows) is not int or type(cols) is not int):
        raise ValueError("Kích thước phòng không hợp lệ")
    
    try:
        new_rows = int(rows)
        new_cols = int(cols)
    except:
        raise ValueError("Kích thước phòng không hợp lệ")
    if(not 1 <= new_rows <= 26 or not 1 <= new_cols <= 30):
        raise ValueError("Kích thước phòng không hợp lệ")

    hall = [["."] * new_cols for _ in range(new_rows)]

    return hall

def make_sample_hall():
    """Có sẵn. Phòng 5 hàng x 10 ghế với các ghế trong BOOKED đã đặt."""
    hall = make_hall(5, 10)
    for seat in BOOKED:
        book(hall, seat)
    return hall


def render(hall):
    """Có sẵn. Chuỗi nhiều dòng vẽ sơ đồ, ví dụ "A  . . X X . . . . . .", dòng cuối là màn hình."""
    lines = [f"{chr(65 + r)}  " + " ".join(row) for r, row in enumerate(hall)]
    return "\n".join(lines + ["   " + "MÀN HÌNH".center(2 * len(hall[0]) - 1, "=")])


def parse_seat(hall, text):
    """Đổi "C5" (chữ thường được) thành bộ (chỉ số hàng, chỉ số ghế) tính từ 0. Sai dạng (một chữ cái rồi số nguyên)
    báo ValueError("Ghế không hợp lệ"); hàng hoặc số ghế ngoài phòng báo ValueError("Ghế ngoài phòng chiếu")."""
    text = text.strip().upper()
    
    # Chuẩn hóa ngay trong hàm: bỏ khoảng trắng hai đầu, đổi sang chữ hoa.
    seat = text.strip().upper()

    # Dạng hợp lệ: một chữ cái ASCII rồi tới phần số (ví dụ A5, A10).
    if len(seat) < 2 or not seat[0].isascii() or not seat[0].isalpha() or not seat[1:].isascii() or not seat[1:].isdigit():
        raise ValueError("Ghế không hợp lệ")

    row_number = ord(seat[0]) - ord("A")   # A -> 0, B -> 1, ...
    col_number = int(seat[1:]) - 1         # ghế đánh số từ 1 -> chỉ số từ 0

    # Chặn cả hai phía: vượt hàng/ghế và số ghế <= 0 (A0 thành chỉ số -1).
    if not 0 <= row_number < len(hall) or not 0 <= col_number < len(hall[0]):
        raise ValueError("Ghế ngoài phòng chiếu")

    return (row_number, col_number)



def book(hall, text):
    """Đặt ghế; ghế đã đặt báo ValueError("Ghế <GHẾ> đã có người đặt"). Trả về tên ghế chuẩn ("C5")."""
    seat = text.strip().upper()          # tên chuẩn để trả về và in thông báo
    row, col = parse_seat(hall, seat)

    if hall[row][col] == "X":
        raise ValueError(f"Ghế {seat} đã có người đặt")

    hall[row][col] = "X"

    return seat


def cancel(hall, text):
    """Hủy đặt ghế; ghế đang trống báo ValueError("Ghế <GHẾ> chưa được đặt"). Trả về tên ghế chuẩn."""
    seat = text.strip().upper()          # tên chuẩn để trả về và in thông báo
    row, col = parse_seat(hall, seat)

    if hall[row][col] == ".":
        raise ValueError(f"Ghế {seat} chưa được đặt")

    hall[row][col] = "."

    return seat


def free_count(hall):
    """(số ghế trống, tổng số ghế)."""
    count_empty = 0
    total_chair = 0

    for rows in hall:
        for col in rows:
            total_chair += 1
            if col == ".":
                count_empty += 1

    return (count_empty, total_chair)
    


def find_block(hall, k):
    """Tên ghế đầu và ghế cuối của k ghế trống liền nhau đầu tiên (xét hàng A trước, trong hàng từ trái sang phải),
    ví dụ ("A5", "A7"); không có trả None. Mỗi hàng duyệt một lượt."""
    for rows_idx, row_val in enumerate(hall):
        total_consecuty = 0
        start_point = None
        end_point = None

        for col_idx, col_val in enumerate(row_val):
            if col_val == ".":
                if total_consecuty == 0:
                    start_point = chr(65 + rows_idx) + str(col_idx + 1)

                total_consecuty += 1
                if total_consecuty == k:
                    end_point = chr(65 + rows_idx) + str(col_idx + 1)
                    return (start_point, end_point)
            else:
                total_consecuty = 0

    return None