"""Lịch suất chiếu Galaxy Cinema: xếp theo giờ hoặc theo ghế trống, thêm suất, đặt vé."""


def make_shows():
    """Có sẵn. Dữ liệu mẫu: list các suất [mã suất, tên phim, giờ HH:MM, số ghế trống]."""
    return [["S1", "Mắt Biếc 2", "19:30", 42], ["S2", "Lật Mặt 8", "09:15", 120], ["S3", "Mắt Biếc 2", "14:00", 5],
            ["S4", "Hoạt hình Tí Hon", "10:45", 0], ["S5", "Lật Mặt 8", "21:50", 42]]


def check_time(text):
    """Giờ dạng HH:MM từ 08:00 đến 23:59; trả chuỗi đã bỏ khoảng trắng."""
    raw = text.strip() if isinstance(text, str) else ""
    if (
        len(raw) != 5
        or raw[2] != ":"
        or not (raw[:2].isascii() and raw[:2].isdigit())
        or not (raw[3:].isascii() and raw[3:].isdigit())
    ):
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")

    hour = int(raw[:2])
    minute = int(raw[3:])
    if not (8 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")
    return raw


def find_show(shows, code):
    """Suất có mã code (không phân biệt hoa thường); không có thì ValueError."""
    target_code = code.strip().upper() if isinstance(code, str) else ""
    for show in shows:
        if show[0].upper() == target_code:
            return show
    raise ValueError(f"Không có suất {target_code}")


def _parse_int_in_range(text, low, high, error_message):
    """Chuyển text thành số nguyên nằm trong [low, high], loại trừ bool/thập phân/chữ."""
    if isinstance(text, int) and not isinstance(text, bool):
        value = text
    elif isinstance(text, str):
        raw = text.strip()
        digits = raw[1:] if raw.startswith(("+", "-")) else raw
        if not (digits.isascii() and digits.isdigit()):
            raise ValueError(error_message)
        value = int(raw)
    else:
        raise ValueError(error_message)

    if not low <= value <= high:
        raise ValueError(error_message)
    return value


def add_show(shows, code, film, time_text, seats_text):
    """Thêm suất; trả mã suất."""
    show_code = code.strip().upper() if isinstance(code, str) else ""
    if not show_code or any(show[0].upper() == show_code for show in shows):
        raise ValueError(f"Mã suất trống hoặc đã có: {show_code}")

    film_name = film.strip() if isinstance(film, str) else ""
    if not film_name:
        raise ValueError("Tên phim không được để trống")

    valid_time = check_time(time_text)
    seats = _parse_int_in_range(seats_text, 0, 200, "Số ghế phải là số nguyên từ 0 đến 200")
    shows.append([show_code, film_name, valid_time, seats])
    return show_code


def _show_key(show, mode):
    """Trả về khóa ưu tiên đứng trước theo mode ('gio' hoặc 'ghe')."""
    if mode == "gio":
        return (show[2], show[0])
    return (-show[3], show[0])


def sort_shows(shows, mode):
    """(list MỚI đã xếp, số lượt) bằng Bubble sort có cờ; mode "gio": giờ tăng dần, "ghe": ghế trống giảm dần; cùng khóa theo mã."""
    if mode not in ("gio", "ghe"):
        raise ValueError("Chế độ sắp xếp không hợp lệ")

    copied = [show[:] for show in shows]
    n = len(copied)
    if n <= 1:
        return (copied, 0)

    passes = 0
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            if _show_key(copied[j + 1], mode) < _show_key(copied[j], mode):
                copied[j], copied[j + 1] = copied[j + 1], copied[j]
                swapped = True
        passes += 1
        if not swapped:
            break
    return (copied, passes)


def book(shows, code, qty_text):
    """Đặt qty vé (1 đến 10) cho suất code; trả số ghế còn lại."""
    show = find_show(shows, code)
    qty = _parse_int_in_range(qty_text, 1, 10, "Số vé phải từ 1 đến 10")
    if qty > show[3]:
        raise ValueError(f"Suất {show[0]} chỉ còn {show[3]} ghế")

    show[3] -= qty
    return show[3]
