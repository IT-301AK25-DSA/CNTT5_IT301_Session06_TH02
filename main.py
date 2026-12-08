"""Chương trình menu dòng lệnh sơ đồ ghế CGV. Chạy: python main.py"""
from ghe_cgv import make_sample_hall, render, book, cancel, free_count, find_block


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== CGV VINCOM BÀ TRIỆU - PHÒNG 3 =====")
    print("1. Xem sơ đồ ghế")
    print("2. Đặt ghế")
    print("3. Hủy ghế")
    print("4. Tìm ghế ngồi cùng nhau")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    hall = make_sample_hall()

    while True:
        show_menu()

        choice = input("Chọn chức năng (1-5): ")
        match(choice):
            case "1":
                print(render(hall))

                available, total = free_count(hall)

                print(f"Còn trống {available}/{total} ghế")
            case "2":
                seat = input("Ghế (ví dụ C5): ").strip().upper()

                try:
                    seat_booked = book(hall, seat)
                    print(f"Đã đặt ghế {seat_booked}.")

                except ValueError as error:
                    print(f"Lỗi: {error}")
            case "3":
                seat = input("Ghế (ví dụ C5): ").strip().upper()
                
                try:
                    seat_canceled = cancel(hall, seat)
                    print(f"Đã hủy ghế {seat_canceled}.")
                
                except ValueError as error:
                    print(f"Lỗi: {error}")
            case "4":
                num_text = input("Số người: ").strip()
                # Chặn ngay tại menu: số nguyên 1..10 (bẫy 5), trước khi gọi hàm tìm khối.
                if not num_text.isascii() or not num_text.isdigit() or not 1 <= int(num_text) <= 10:
                    print("Lỗi: Số người phải là số nguyên từ 1 đến 10")
                    continue
                seat_recommend = find_block(hall, int(num_text))
                if seat_recommend is None:
                    print("Không còn đủ ghế liền nhau.")
                else:
                    print(f"Gợi ý: {seat_recommend[0]} đến {seat_recommend[1]}")
            case "5":
                print("Chúc quý khách xem phim vui vẻ!")
                break

            case _:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
