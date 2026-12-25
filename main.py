"""Chương trình menu dòng lệnh sổ tour Vietravel. Chạy: python main.py"""
from so_tour import TourBook, make_rows, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETRAVEL - LỊCH KHỞI HÀNH TOUR =====")
    print("1. Xem lịch tour")
    print("2. Thêm tour")
    print("3. Đặt chỗ")
    print("4. Tìm tour gần nhất còn đủ chỗ")
    print("5. Đếm tour trong khoảng ngày")
    print("6. Đo bản cũ và bản mới")
    print("7. Thoát")


def handle(choice, book):
    """Thực hiện một chức năng từ 1 đến 6."""
    if choice == "1":
        for date, code, seats in book.listing():
            print("%s | %s | còn %d chỗ" % (date, code, seats))
    elif choice == "2":
        date_text = input("Ngày khởi hành: ")
        code = input("Mã tour: ")
        seats_text = input("Số chỗ: ")
        print("Đã thêm", book.add(date_text, code, seats_text))
    elif choice == "3":
        code = input("Mã tour: ")
        seats_text = input("Số chỗ đặt: ")
        print("Đặt xong, tour còn %d chỗ" % book.book(code, seats_text))
    elif choice == "4":
        date_text = input("Từ ngày: ")
        seats_text = input("Số chỗ cần: ")
        tour = book.next_tour(date_text, seats_text)
        if tour is None:
            print("Không có tour phù hợp")
        else:
            date, code, seats = tour
            print("Tour gần nhất: %s ngày %s (còn %d chỗ)" % (code, date, seats))
    elif choice == "5":
        start_text = input("Từ ngày: ")
        end_text = input("Đến ngày: ")
        print("Có %d tour" % book.count_between(start_text, end_text))
    else:
        print("n | bản cũ (ms) | bản mới (ms)")
        for n, old_ms, new_ms in benchmark():
            print("%d | %.1f | %.1f" % (n, old_ms, new_ms))


def main():
    """Vòng lặp menu dùng TourBook; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    book = TourBook(make_rows())
    try:
        while True:
            show_menu()
            choice = input("Chọn chức năng (1-7): ").strip()
            if choice == "7":
                break
            if choice not in ("1", "2", "3", "4", "5", "6"):
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 7.")
                continue
            try:
                handle(choice, book)
            except ValueError as error:
                print("Lỗi:", error)
    except (EOFError, KeyboardInterrupt):
        print()  # người dùng bấm Ctrl+C hoặc hết dữ liệu nhập: thoát êm
    print("Tạm biệt!")


if __name__ == "__main__":
    main()
