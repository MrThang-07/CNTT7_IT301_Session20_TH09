"""Danh sách chia khối đơn giản (ý tưởng của SortedList), so thời gian chèn với insort. Chạy: python nghien_cuu.py"""
from bisect import bisect_left, insort
import random
import timeit


class BlockList:
    """Danh sách luôn tăng dần, lưu thành nhiều khối nhỏ; mỗi khối tối đa 2 * load phần tử."""

    def __init__(self, load=1000):
        self.load = load
        self.blocks = []  # các khối, mỗi khối là một list tăng dần
        self.maxes = []   # phần tử lớn nhất của từng khối, để chọn khối bằng nhị phân

    def add(self, value):
        """Chèn value đúng thứ tự."""
        if not self.blocks:
            self.blocks.append([value])
            self.maxes.append(value)
            return
        # Khối đầu tiên có phần tử lớn nhất >= value; lớn hơn tất cả thì vào khối cuối
        i = min(bisect_left(self.maxes, value), len(self.maxes) - 1)
        block = self.blocks[i]
        insort(block, value)  # chỉ dịch phần tử trong một khối
        self.maxes[i] = block[-1]
        # Khối quá lớn thì tách đôi
        if len(block) > 2 * self.load:
            self.blocks[i:i + 1] = [block[:self.load], block[self.load:]]
            self.maxes[i:i + 1] = [block[self.load - 1], block[-1]]

    def to_list(self):
        """Ghép các khối thành một list."""
        return [value for block in self.blocks for value in block]


def measure(n):
    """Chèn n số ngẫu nhiên vào list (insort) và BlockList; trả (ms insort, ms chia khối)."""
    rng = random.Random(20)
    values = [rng.random() for _ in range(n)]
    plain, blocked = [], BlockList()

    def run_insort():
        for value in values:
            insort(plain, value)

    def run_blocks():
        for value in values:
            blocked.add(value)

    plain_ms = timeit.timeit(run_insort, number=1) * 1000
    block_ms = timeit.timeit(run_blocks, number=1) * 1000
    assert blocked.to_list() == plain, "hai cách cho kết quả khác nhau"
    return plain_ms, block_ms


if __name__ == "__main__":
    print("n | insort (ms) | chia khối (ms)")
    for size in (50000, 200000):
        print("%d | %.1f | %.1f" % ((size,) + measure(size)))
