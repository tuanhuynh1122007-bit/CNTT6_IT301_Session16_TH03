"""Chương trình menu dòng lệnh lịch suất chiếu Galaxy Cinema. Chạy: python main.py"""
from suat_chieu import make_shows, add_show, sort_shows, book


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== GALAXY CINEMA - LỊCH SUẤT CHIẾU =====")
    print("1. Xem suất chiếu")
    print("2. Thêm suất chiếu")
    print("3. Đặt vé")
    print("4. Thoát")


def _show_sorted_schedule(shows):
    """Menu phụ chọn cách xếp lịch chiếu theo giờ hoặc theo số ghế trống."""
    print("1. Theo giờ chiếu")
    print("2. Theo ghế trống")
    sub_choice = input("Xếp theo (1-2): ").strip()
    mode_map = {"1": "gio", "2": "ghe"}
    if sub_choice not in mode_map:
        print("Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.")
        return

    rows, passes = sort_shows(shows, mode_map[sub_choice])
    for code, film, time_str, seats in rows:
        seat_text = "Hết vé" if seats == 0 else f"{seats} ghế trống"
        print(f"{code} | {time_str} | {film} | {seat_text}")
    print(f"(xếp xong sau {passes} lượt)")


def main():
    """Vòng lặp menu; chức năng 1 có menu phụ (1. Theo giờ chiếu, 2. Theo ghế trống); lỗi in "Lỗi: <thông báo>"."""
    shows = make_shows()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-4): ").strip()
        except EOFError:
            break

        try:
            if choice == "1":
                _show_sorted_schedule(shows)
            elif choice == "2":
                code = input("Mã suất: ")
                film = input("Tên phim: ")
                time_text = input("Giờ chiếu (HH:MM): ")
                seats_text = input("Số ghế trống: ")
                added_code = add_show(shows, code, film, time_text, seats_text)
                print(f"Đã thêm suất {added_code}")
            elif choice == "3":
                code = input("Mã suất: ")
                qty_text = input("Số vé: ")
                remaining = book(shows, code, qty_text)
                print(f"Đặt vé thành công. Còn {remaining} ghế")
            elif choice == "4":
                print("Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")
        except ValueError as err:
            print(f"Lỗi: {err}")


if __name__ == "__main__":
    main()
