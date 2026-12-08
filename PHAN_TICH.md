# Phân tích và thiết kế: quầy thu ngân Co.opmart

Ký hiệu: n = số khách quầy 1, m = số khách quầy 2 (cần chuyển sang quầy 1).

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hai quầy | Không nhập thêm | `Quầy 1: 101 -> 104 -> ... -> None` và `Quầy 2: ... -> None` (quầy rỗng in `None`) | Không có lỗi dữ liệu |
| 2. Khách vào quầy | Số quầy (chuỗi, bỏ khoảng trắng đầu/cuối) | `Khách số 111 vào quầy 1.` (số tăng dần 111, 112, ...) | Quầy khác "1", "2" (kể cả rỗng, chữ): `Lỗi: Quầy phải là 1 hoặc 2`; số không bị tốn |
| 3. Đóng quầy 2 | Chọn giải pháp "1" hoặc "2" ở menu phụ | `Đã chuyển <k> khách sang quầy 1.` (k = số khách quầy 2 trước khi gộp; quầy 2 rỗng thì k = 0) | Menu phụ sai: `Lựa chọn không hợp lệ.` rồi quay về menu chính, không gộp |
| 4. Phục vụ khách | Số quầy (chuỗi) | `Quầy 2 phục vụ khách số 103.` | Quầy sai: `Lỗi: Quầy phải là 1 hoặc 2`; quầy trống: `Lỗi: Quầy 2 không có khách` |
| 5. Đo hai giải pháp | Không nhập; n = 500, 1.000, 2.000 | Bảng `n | giải pháp 1 (ms) | giải pháp 2 (ms)`, 2 chữ số thập phân | Không có lỗi dữ liệu |
| 6. Thoát | Không nhập | `Co.opmart cảm ơn quý khách!` | Menu chính sai (chữ, số ngoài 1-6, để trống): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

```
store = make_store()
lặp mãi:
    in menu; đọc lựa chọn
    thử:
        "1": in to_text của hai quầy
        "2": đọc quầy; số = join(store, quầy); in "Khách số <số> vào quầy <quầy>."
        "3": đọc giải pháp; "1" -> merge_v1, "2" -> merge_v2, khác -> in "Lựa chọn không hợp lệ." rồi về menu
             in "Đã chuyển <k> khách sang quầy 1."
        "4": đọc quầy; số = serve(store, quầy); in "Quầy <quầy> phục vụ khách số <số>."
        "5": in tiêu đề, với mỗi (n, ms1, ms2) trong benchmark((500, 1000, 2000)) in một dòng
        "6": in lời chào, thoát vòng lặp
        khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6."
    bắt ValueError: in "Lỗi: <thông báo>"   (chương trình không dừng)
```

Hàm nghiệp vụ (`join`, `serve`, `merge_*`, `benchmark`) không dùng `input()`/`print()`; mọi việc nhập, in nằm ở `main.py`.

## 3. Hai giải pháp

Dữ liệu mẫu sau khi phục vụ khách 103: quầy 1 = `101 -> 104 -> 105 -> 109`, quầy 2 = `106 -> 107 -> 108 -> 110`.

### Giải pháp 1: chèn từng node của quầy 2, mỗi lần tìm lại từ head quầy 1

Ý tưởng: lần lượt tháo node đầu của quầy 2, rồi duyệt từ `head` quầy 1 đến vị trí đúng và chèn vào.

```
Tháo 106: before dừng ở 105 (105.next = 109 >= 106)
  101 -> 104 -> 105 -> [106] -> 109
Tháo 107: đi lại từ 101 ... dừng ở 106
  101 -> 104 -> 105 -> 106 -> [107] -> 109
Tháo 108: đi lại từ 101 ... dừng ở 107
  101 -> 104 -> 105 -> 106 -> 107 -> [108] -> 109
Tháo 110: đi lại từ 101 ... đến 109, 109.next = None nên nối cuối và đổi tail
  101 -> 104 -> 105 -> 106 -> 107 -> 108 -> 109 -> [110]
```

Mã giả:

```
moved = 0
trong khi b không rỗng:
    node = tháo head của b
    nếu a rỗng: node là head và tail của a
    ngược lại nếu node < head của a: chèn đầu
    ngược lại: before = head của a; tiến while before.next và before.next < node;
               chèn node sau before; nếu node là cuối thì tail = node
    moved += 1
b.tail = None; trả moved
```

Số node phải đi qua: mỗi node của b làm một lượt duyệt quầy 1 từ đầu, tối đa n + m node. Tổng xấp xỉ **O(m · (n + m))**, khi n ≈ m là **O(n²)**. Bộ nhớ phụ O(1).

### Giải pháp 2: gộp song song hai con trỏ (merge của merge sort), chỉ đi một lượt

Ý tưởng: hai quầy đã tăng dần, nên dùng hai con trỏ `pa`, `pb`; mỗi bước lấy node nhỏ hơn nối vào cuối dãy kết quả (có `head`, `tail` riêng). Khi một quầy hết thì nối nguyên phần còn lại của quầy kia (không duyệt), dùng đuôi cũ làm `tail`.

```
pa=101 pb=106 -> lấy 101      kết quả: 101
pa=104 pb=106 -> lấy 104      kết quả: 101 -> 104
pa=105 pb=106 -> lấy 105      kết quả: ... -> 105
pa=109 pb=106 -> lấy 106      kết quả: ... -> 106
pa=109 pb=107 -> lấy 107
pa=109 pb=108 -> lấy 108
pa=109 pb=110 -> lấy 109      pa hết
còn pb=110: nối cả phần còn lại, tail = đuôi cũ của quầy 2 (110)
```

Mã giả:

```
pa, pb = a.head, b.head; head = tail = None; moved = 0
trong khi pa và pb đều còn:
    lấy node nhỏ hơn (nếu từ b thì moved += 1), tiến con trỏ tương ứng
    nối node vào cuối kết quả (đổi head nếu kết quả đang rỗng)
phần còn lại (pa hoặc pb): nối nguyên đoạn, tail = đuôi cũ của quầy đó
    (nếu là đoạn của b thì đếm thêm vào moved)
a.head, a.tail = head, tail; b.head = b.tail = None; trả moved
```

Mỗi node chỉ được xét một lần: **O(n + m)** thời gian, bộ nhớ phụ O(1). Chỉ đổi con trỏ `next`, không tạo node mới, không dùng list.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(m·(n+m)), khi n ≈ m là O(n²); n = 2.000 mất ≈ 91 ms | O(n+m); n = 2.000 mất ≈ 0,15 ms (nhanh hơn ≈ 600 lần); 2 x 100.000 khách trong 1 giây |
| Bộ nhớ phụ | O(1) | O(1) (vài con trỏ) |
| Độ dễ đọc | Dễ hiểu, giống cách người chèn từng khách, nhưng nhiều nhánh (chèn đầu, giữa, cuối) | Ngắn gọn về ý tưởng, nhưng phải cẩn thận phần "nối đoạn còn lại" và `tail` |
| Dễ bảo trì | Dễ sửa từng nhánh; dễ sai `tail` khi nối cuối | Ít nhánh; điểm dễ sai tập trung ở đoạn còn lại và `tail` |
| Phù hợp ngày đông khách | Không: thời gian tăng theo bình phương, kiểm thử tải hàng nghìn khách đã chậm | Có: tăng tuyến tính theo số khách, chịu được hàng trăm nghìn khách |

Phiên bản Python, máy đo: Python 3.12.3, Linux x86_64 (1 nhân CPU, môi trường soạn bài; trung bình 3 lần chạy, làm tròn). Khi nộp, bạn nên chạy lại chức năng 5 trên máy của mình và thay số.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 500 | 5,88 | 0,04 |
| 1.000 | 23,20 | 0,08 |
| 2.000 | 91,67 | 0,15 |

Nhận xét số đo: n tăng gấp đôi thì giải pháp 1 chậm gấp xấp xỉ 4 lần (5,9 → 23,2 → 91,7), đúng với O(n²); giải pháp 2 chỉ tăng gấp xấp xỉ 2 lần, đúng với O(n).

Lựa chọn và lý do: chọn **giải pháp 2**. Cả hai đều đúng và không tốn bộ nhớ phụ, nhưng giải pháp 2 chạy tuyến tính nên chịu được ngày đông khách, còn giải pháp 1 chậm theo bình phương. Giải pháp 1 chỉ có lợi khi quầy 2 rất ít khách (m nhỏ so với n), khi đó chi phí gần bằng m·n vẫn nhỏ; giữ lại để đối chiếu kết quả khi kiểm thử.
