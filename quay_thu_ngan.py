"""Nghiệp vụ gộp hàng chờ khi đóng quầy thu ngân ở siêu thị Co.opmart.

Khách lấy số thứ tự đến (số nguyên tăng dần) rồi vào quầy 1 hoặc 2; mỗi quầy là danh sách liên kết đơn có head, tail,
khách đứng theo số tăng dần. Đóng quầy 2 thì chuyển khách sang quầy 1, giữ thứ tự theo số.
Không dùng list Python để lưu hàng chờ.
"""
import timeit


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class Lane:
    """Danh sách liên kết đơn có head, tail."""

    def __init__(self):
        self.head = None
        self.tail = None

    def add_last(self, value):
        """Có sẵn. Thêm value sau tail."""
        node = Node(value)
        if self.head is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node

    def remove_first(self):
        """Có sẵn. Lấy giá trị ở head; rỗng báo IndexError("danh sách rỗng, không có phần tử để lấy")."""
        if self.head is None:
            raise IndexError("danh sách rỗng, không có phần tử để lấy")
        value = self.head.value
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        return value

    def to_text(self):
        """Có sẵn. Chuỗi dạng "101 -> 104 -> None"."""
        parts, current = [], self.head
        while current is not None:
            parts.append(str(current.value))
            current = current.next
        return " -> ".join(parts + ["None"])


class Store:
    """Có sẵn. Hai quầy và số thứ tự sẽ cấp tiếp theo."""

    def __init__(self):
        self.lanes = (Lane(), Lane())
        self.next_number = 101


def make_store():
    """Có sẵn. Siêu thị mẫu: số 101 đến 110 đã vào hai quầy."""
    store = Store()
    for number, lane in [(101, 0), (102, 1), (103, 1), (104, 0), (105, 0), (106, 1), (107, 1), (108, 1), (109, 0), (110, 1)]:
        store.lanes[lane].add_last(number)
    store.next_number = 111
    store.lanes[1].remove_first()                # khách 102 đã được phục vụ trước đó
    return store


def make_big_lanes(n):
    """Có sẵn. Hai quầy giả lập, mỗi quầy n khách: quầy 1 số chẵn, quầy 2 số lẻ."""
    a, b = Lane(), Lane()
    for k in range(n):
        a.add_last(2 * k)
        b.add_last(2 * k + 1)
    return a, b


def lane_index(text):
    """Có sẵn. "1" -> 0, "2" -> 1; sai báo ValueError("Quầy phải là 1 hoặc 2")."""
    text = text.strip()
    if text not in ("1", "2"):
        raise ValueError("Quầy phải là 1 hoặc 2")
    return int(text) - 1


def join(store, lane_text):
    """Cấp số tiếp theo cho khách vào quầy lane_text, trả về số đó."""
    index = lane_index(lane_text)            # kiểm tra quầy trước, sai thì không tốn số
    number = store.next_number
    store.lanes[index].add_last(number)
    store.next_number = number + 1
    return number


def serve(store, lane_text):
    """Quầy lane_text phục vụ khách đầu hàng, trả về số; quầy trống báo ValueError("Quầy <k> không có khách")."""
    index = lane_index(lane_text)
    lane = store.lanes[index]
    if lane.head is None:
        raise ValueError(f"Quầy {index + 1} không có khách")
    return lane.remove_first()


def merge_v1(a, b):
    """Giải pháp 1. Chuyển mọi node của b sang a để a tăng dần theo số; b thành rỗng; không tạo node mới, không dùng list;
    head, tail của cả hai đúng. Trả về số khách đã chuyển."""
    moved = 0
    while b.head is not None:
        node = b.head                        # tháo node đầu của quầy 2
        b.head = node.next
        node.next = None
        if a.head is None:                   # quầy 1 rỗng: node thành head và tail
            a.head = node
            a.tail = node
        elif node.value < a.head.value:      # nhỏ hơn mọi khách quầy 1: chen vào đầu
            node.next = a.head
            a.head = node
        else:                                # tìm lại từ head: dừng sau node cuối có số nhỏ hơn
            before = a.head
            while before.next is not None and before.next.value < node.value:
                before = before.next
            node.next = before.next
            before.next = node
            if node.next is None:            # nối vào cuối: tail đổi
                a.tail = node
        moved += 1
    b.tail = None
    return moved


def merge_v2(a, b):
    """Giải pháp 2: cùng kết quả, cách làm khác, nhanh hơn rõ rệt; hai quầy 100.000 khách mỗi quầy trong 1 giây."""
    old_a_tail, old_b_tail = a.tail, b.tail
    pa, pb = a.head, b.head
    head = None                              # đầu và đuôi của dãy kết quả
    tail = None
    moved = 0
    while pa is not None and pb is not None:  # duyệt song song, mỗi node đi qua đúng một lần
        if pb.value < pa.value:
            take = pb
            pb = pb.next
            moved += 1
        else:
            take = pa
            pa = pa.next
        if tail is None:
            head = take
        else:
            tail.next = take
        tail = take
    if pa is not None:                       # quầy 1 còn dư: đuôi cũ của quầy 1 vẫn là đuôi
        rest, last = pa, old_a_tail
    else:                                    # quầy 2 còn dư (hoặc không còn gì)
        rest, last = pb, old_b_tail
        walk = pb
        while walk is not None:
            moved += 1
            walk = walk.next
    if rest is not None:
        if tail is None:
            head = rest
        else:
            tail.next = rest
        tail = last
    a.head = head
    a.tail = tail
    b.head = None
    b.tail = None
    return moved


def benchmark(sizes, number=1):
    """Với từng n: đo (ms) mỗi giải pháp trên một cặp make_big_lanes(n) mới (thời gian tạo không tính). Trả về list bộ (n, ms 1, ms 2)."""
    rows = []
    for n in sizes:
        total_1 = 0.0
        total_2 = 0.0
        for _ in range(number):              # mỗi lần đo dùng cặp quầy mới vì gộp làm quầy 2 rỗng
            a, b = make_big_lanes(n)
            total_1 += timeit.timeit(lambda: merge_v1(a, b), number=1)
            a, b = make_big_lanes(n)
            total_2 += timeit.timeit(lambda: merge_v2(a, b), number=1)
        rows.append((n, total_1 * 1000 / number, total_2 * 1000 / number))
    return rows
