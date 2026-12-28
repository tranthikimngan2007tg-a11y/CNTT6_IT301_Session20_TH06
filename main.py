"""Chương trình menu dòng lệnh tra bưu gửi VNPost. Chạy: python main.py"""
from buu_gui import Tracker, make_codes, check_code, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VNPOST - TRA BƯU GỬI EMS =====")
    print("1. Xem bưu gửi trong kho")
    print("2. Nhận bưu gửi")
    print("3. Phát xong bưu gửi")
    print("4. Kiểm tra hàng loạt")
    print("5. Đo so sánh list và set")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    tracker = Tracker(make_codes())
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()
        if choice == "1":
            for index, code in enumerate(tracker.codes):
                print("%d. %s" % (index, code))
        elif choice == "2":
            text = input("Số hiệu: ")
            try:
                code, index = tracker.add(text)
            except ValueError as error:
                print("Lỗi: %s" % error)
                continue
            print("Đã nhận %s ở vị trí %d" % (code, index))
        elif choice == "3":
            text = input("Số hiệu: ")
            try:
                code = tracker.deliver(text)
            except ValueError as error:
                print("Lỗi: %s" % error)
                continue
            print("Đã phát %s" % code)
        elif choice == "4":
            text = input("Nhập các số hiệu (cách nhau bởi khoảng trắng hoặc dấu phẩy): ")
            try:
                found, missing = tracker.batch(text)
            except ValueError as error:
                print("Lỗi: %s" % error)
                continue
            print("Có %d/%d số hiệu trong kho" % (len(found), len(found) + len(missing)))
            if missing:
                print("Không có: %s" % ", ".join(missing))
        elif choice == "5":
            rows = benchmark()
            print("n | list nhị phân (ms) | set (ms) | list (KB) | set (KB)")
            for n, ms_list, ms_set, kb_list, kb_set in rows:
                print("%d | %.1f | %.1f | %d | %d" % (n, ms_list, ms_set, kb_list, kb_set))
        elif choice == "6":
            print("Kho còn %d bưu gửi. Tạm biệt!" % len(tracker.codes))
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
