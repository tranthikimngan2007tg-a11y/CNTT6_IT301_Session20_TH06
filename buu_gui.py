"""Tra số hiệu bưu gửi EMS của Bưu điện Việt Nam (VNPost): list xếp sẵn + tìm kiếm nhị phân và set; đo thời gian, bộ nhớ."""
from bisect import bisect_left
import random
import re
import sys
import timeit


def make_codes():
    """Có sẵn. Dữ liệu mẫu: các số hiệu đang lưu kho, đã xếp tăng dần."""
    return ["EE100200301VN", "EE100200315VN", "EE100200342VN", "EE100200388VN", "EE100200410VN",
            "EE100200457VN", "EE100200493VN", "EE100200520VN"]


def check_code(text):
    """Số hiệu dạng EE + 9 chữ số + VN (không phân biệt hoa thường); trả chuỗi viết hoa."""
    code = text.strip().upper()
    if not re.fullmatch(r"EE[0-9]{9}VN", code):
        raise ValueError("Số hiệu phải có dạng EE, 9 chữ số, VN")
    return code


class Tracker:
    """Kho bưu gửi: codes là list luôn xếp tăng dần, code_set là set cùng nội dung (hai cấu trúc luôn khớp)."""

    def __init__(self, codes=()):
        self.codes = sorted(codes)
        self.code_set = set(self.codes)

    def has_list(self, code):
        """Có số hiệu trong list không: tìm vị trí bằng bisect rồi so một phần tử; không dùng in trên list."""
        code = code.strip().upper()
        index = bisect_left(self.codes, code)
        return index < len(self.codes) and self.codes[index] == code

    def has_set(self, code):
        """Có số hiệu trong set không."""
        return code.strip().upper() in self.code_set

    def add(self, text):
        """Nhận bưu gửi vào kho; trả (số hiệu, vị trí trong list)."""
        code = check_code(text)
        if code in self.code_set:
            raise ValueError("Số hiệu đã có: %s" % code)
        # Chèn vào đúng vị trí để list luôn xếp tăng dần và khớp với set.
        index = bisect_left(self.codes, code)
        self.codes.insert(index, code)
        self.code_set.add(code)
        return code, index

    def deliver(self, text):
        """Phát xong: bỏ số hiệu khỏi cả list và set; trả số hiệu."""
        code = check_code(text)
        if code not in self.code_set:
            raise ValueError("Không có số hiệu: %s" % code)
        # Xóa ở cả list và set để hai cấu trúc luôn khớp nhau.
        index = bisect_left(self.codes, code)
        self.codes.pop(index)
        self.code_set.remove(code)
        return code

    def batch(self, text):
        """Kiểm tra nhiều số hiệu (cách nhau bởi khoảng trắng hoặc dấu phẩy); trả (list có, list không có) theo thứ tự nhập."""
        tokens = text.replace(",", " ").split()
        if not tokens:
            raise ValueError("Chưa nhập số hiệu nào")
        # Kiểm tra định dạng toàn bộ trước để một số hiệu sai làm cả lượt báo lỗi.
        codes = [check_code(token) for token in tokens]
        found = []
        missing = []
        for code in codes:
            if self.has_list(code):
                found.append(code)
            else:
                missing.append(code)
        return found, missing


def benchmark(sizes=(100000, 200000, 400000), queries=20000):
    """Mỗi n một dòng (n, ms list nhị phân, ms set, KB list, KB set) cho cùng queries số hiệu ngẫu nhiên; hạt giống 20."""
    rng = random.Random(20)
    query_codes = ["EE%09dVN" % rng.randrange(10 ** 9) for _ in range(queries)]
    rows = []
    for n in sizes:
        codes = sorted("EE%09dVN" % number for number in rng.sample(range(10 ** 9), n))
        tracker = Tracker(codes)
        # Đo thời gian tra cùng một danh sách truy vấn bằng hai cách (lấy lần chạy nhanh nhất).
        list_seconds = min(timeit.repeat(lambda: [tracker.has_list(code) for code in query_codes], number=1, repeat=3))
        set_seconds = min(timeit.repeat(lambda: [tracker.has_set(code) for code in query_codes], number=1, repeat=3))
        kb_list = round(sys.getsizeof(tracker.codes) / 1024)
        kb_set = round(sys.getsizeof(tracker.code_set) / 1024)
        rows.append((n, round(list_seconds * 1000, 1), round(set_seconds * 1000, 1), kb_list, kb_set))
    return rows
