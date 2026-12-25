"""Sổ lịch khởi hành tour Vietravel: viết lại bản cũ duyệt tuần tự bằng tìm kiếm nhị phân, giữ nguyên kết quả và lỗi."""
from bisect import bisect_left, bisect_right, insort
import random
import timeit


def make_rows():
    """Có sẵn. Dữ liệu mẫu: (ngày khởi hành, mã tour, số chỗ còn)."""
    return [("2027-01-05", "VT0003", 12), ("2027-01-05", "VT0001", 0), ("2027-01-12", "VT0004", 4),
            ("2027-01-19", "VT0002", 20), ("2027-01-26", "VT0005", 2), ("2027-02-02", "VT0006", 30)]


def check_code(text):
    """Có sẵn. Mã tour dạng VT và 4 chữ số (không phân biệt hoa thường); trả mã viết hoa."""
    c = text.strip().upper()
    if len(c) != 6 or c[:2] != "VT" or not c[2:].isdigit():
        raise ValueError("Mã tour phải có dạng VT và 4 chữ số")
    return c


def check_date(text):
    """Có sẵn. Ngày dạng YYYY-MM-DD (tháng 01-12, ngày 01-31); trả chuỗi đã bỏ khoảng trắng."""
    t = text.strip()
    p = t.split("-")
    if len(t) != 10 or len(p) != 3 or not all(x.isdigit() for x in p) or len(p[0]) != 4 \
            or not 1 <= int(p[1]) <= 12 or not 1 <= int(p[2]) <= 31:
        raise ValueError("Ngày phải có dạng YYYY-MM-DD")
    return t


def check_seats(text):
    """Có sẵn. Số chỗ nguyên từ 1 đến 60 (khi thêm tour, đặt chỗ, tìm tour); trả int."""
    t = text.strip()
    if not t.isdigit() or not 1 <= int(t) <= 60:
        raise ValueError("Số chỗ phải là số nguyên từ 1 đến 60")
    return int(t)


class SlowTourBook:
    """Có sẵn. Bản cũ: đúng nhưng chậm. Lịch xếp theo (ngày, mã); mọi thao tác duyệt từ đầu danh sách."""

    def __init__(self, rows=()):
        self.rows = sorted([list(r) for r in rows])

    def add(self, date_text, code, seats_text):
        """Có sẵn. Thêm tour (kiểm tra theo thứ tự: mã, trùng mã, ngày, số chỗ); trả mã."""
        c = check_code(code)
        for row in self.rows:
            if row[1] == c:
                raise ValueError("Mã tour đã có: " + c)
        d, s = check_date(date_text), check_seats(seats_text)
        self.rows.append([d, c, s])
        self.rows.sort()
        return c

    def book(self, code, seats_text):
        """Có sẵn. Đặt chỗ; trả số chỗ còn lại."""
        c, k = check_code(code), check_seats(seats_text)
        for row in self.rows:
            if row[1] == c:
                if row[2] < k:
                    raise ValueError("Tour %s chỉ còn %d chỗ" % (c, row[2]))
                row[2] -= k
                return row[2]
        raise ValueError("Không có tour: " + c)

    def next_tour(self, date_text, seats_text):
        """Có sẵn. Tour đầu tiên (theo ngày, rồi mã) khởi hành từ ngày date trở đi và còn ít nhất seats chỗ; không có thì None."""
        d, k = check_date(date_text), check_seats(seats_text)
        for row in self.rows:
            if row[0] >= d and row[2] >= k:
                return tuple(row)
        return None

    def count_between(self, start_text, end_text):
        """Có sẵn. Số tour khởi hành từ start đến end (gồm cả hai đầu)."""
        a, b = check_date(start_text), check_date(end_text)
        if a > b:
            raise ValueError("Khoảng ngày không hợp lệ: %s - %s" % (a, b))
        return sum(1 for row in self.rows if a <= row[0] <= b)

    def listing(self):
        """Có sẵn. Toàn bộ lịch: list (ngày, mã, số chỗ còn)."""
        return [tuple(row) for row in self.rows]


class TourBook:
    """Bản mới: cùng kết quả và cùng thông báo lỗi với SlowTourBook, nhưng không duyệt từ đầu danh sách."""

    def __init__(self, rows=()):
        # keys: list (ngày, mã) luôn tăng dần, dùng để tìm kiếm nhị phân
        # seats: từ điển mã -> số chỗ còn, tra và cập nhật O(1)
        rows = list(rows)
        self.keys = sorted((date, code) for date, code, _ in rows)
        self.seats = {code: left for _, code, left in rows}

    def add(self, date_text, code, seats_text):
        """Thêm tour; trả mã."""
        # Thứ tự kiểm tra giống bản cũ: mã, trùng mã, ngày, số chỗ
        new_code = check_code(code)
        if new_code in self.seats:
            raise ValueError("Mã tour đã có: " + new_code)
        date, seats = check_date(date_text), check_seats(seats_text)
        # Chèn đúng vị trí để keys vẫn tăng dần
        insort(self.keys, (date, new_code))
        self.seats[new_code] = seats
        return new_code

    def book(self, code, seats_text):
        """Đặt chỗ; trả số chỗ còn lại."""
        tour_code, wanted = check_code(code), check_seats(seats_text)
        if tour_code not in self.seats:
            raise ValueError("Không có tour: " + tour_code)
        left = self.seats[tour_code]
        if left < wanted:
            raise ValueError("Tour %s chỉ còn %d chỗ" % (tour_code, left))
        self.seats[tour_code] = left - wanted
        return self.seats[tour_code]

    def next_tour(self, date_text, seats_text):
        """Tour đầu tiên từ ngày date còn ít nhất seats chỗ: nhảy thẳng tới ngày date bằng bisect rồi đi tiếp."""
        date, wanted = check_date(date_text), check_seats(seats_text)
        # (date,) đứng trước mọi (date, mã) nên đây là tour đầu tiên từ ngày date
        start = bisect_left(self.keys, (date,))
        # Đi theo chỉ số, không cắt list (keys[start:] sẽ sao chép O(n))
        for i in range(start, len(self.keys)):
            tour_date, code = self.keys[i]
            if self.seats[code] >= wanted:
                return (tour_date, code, self.seats[code])
        return None

    def count_between(self, start_text, end_text):
        """Số tour từ start đến end (gồm cả hai đầu): hiệu hai vị trí bisect."""
        start, end = check_date(start_text), check_date(end_text)
        if start > end:
            raise ValueError("Khoảng ngày không hợp lệ: %s - %s" % (start, end))
        # "~" đứng sau mọi mã VTxxxx nên (end, "~") nằm sau tất cả tour của ngày end
        return bisect_right(self.keys, (end, "~")) - bisect_left(self.keys, (start,))

    def listing(self):
        """Toàn bộ lịch: list (ngày, mã, số chỗ còn)."""
        return [(date, code, self.seats[code]) for date, code in self.keys]


def fake_rows(rng, count):
    """Có sẵn. count tour giả trong năm 2027, mỗi tour 0 đến 40 chỗ còn."""
    return [("2027-%02d-%02d" % (rng.randint(1, 12), rng.randint(1, 28)), "VT%04d" % k, rng.randint(0, 40)) for k in range(count)]


def benchmark(sizes=(2500, 5000, 10000), queries=300):
    """Mỗi n một dòng (n, ms bản cũ, ms bản mới) cho cùng queries lượt (tìm tour, đếm tour, đặt 1 chỗ); hạt giống 20."""
    result = []
    for n in sizes:
        rng = random.Random(20)
        rows = fake_rows(rng, n)
        # Sinh sẵn các lượt để hai bản làm đúng cùng một việc và không tính thời gian sinh dữ liệu
        plan = []
        for _ in range(queries):
            month = rng.randint(1, 12)
            start = "2027-%02d-%02d" % (month, rng.randint(1, 28))
            end = "2027-%02d-28" % rng.randint(month, 12)
            # Mã hợp lệ chỉ có 4 chữ số nên chỉ đặt trong 10.000 tour đầu
            code = "VT%04d" % rng.randrange(min(n, 10000))
            plan.append((start, end, str(rng.randint(1, 10)), code))

        times = []
        for book_class in (SlowTourBook, TourBook):
            book = book_class(rows)

            def run():
                for start, end, seats, code in plan:
                    book.next_tour(start, seats)
                    book.count_between(start, end)
                    try:
                        book.book(code, "1")
                    except ValueError:
                        pass  # tour đã hết chỗ: vẫn tính là một lượt đặt

            times.append(timeit.timeit(run, number=1) * 1000)
        result.append((n, times[0], times[1]))
    return result
