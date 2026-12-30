# Phân tích và thiết kế: gợi ý combo dùng hết voucher

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `find_combo_brute` | `prices: list[int]` (giá nghìn đồng, có thể 0/âm), `voucher: int` | Bộ `(i, j)` đầu tiên theo thứ tự hai vòng lặp với `i < j`, `prices[i] > 0`, `prices[j] > 0`, `prices[i] + prices[j] == voucher` | Bẫy 1: một dịch vụ 480, voucher 960 → `None` (không tự ghép với chính nó, vì vòng trong chạy từ `i+1`). Bẫy 2: giá 0/âm bị bỏ qua, voucher 150 → `None`. Bẫy 3: list rỗng → `None`. Bẫy 4: luôn cùng kết luận None/không None với bản băm. |
| `find_combo_hash` | như trên | Một bộ `(i, j)` hợp lệ với `i < j` (thường là cặp gặp trước theo duyệt một lượt, có thể khác cặp của vét cạn nhưng vẫn đúng tổng) | Giống vét cạn ở cả bẫy 1, 2, 3; riêng thứ tự cặp có thể khác (bẫy 4 cho phép hai cặp khác nhau, miễn đều hợp lệ). Từ điển luôn giữ vị trí **đầu tiên** của mỗi giá. |
| `suggest` | `services: list[tuple[str, int]]`, `voucher: int` | Chuỗi `"Voucher 730: Spa + Tour nửa ngày (480 + 250)"` (tên theo thứ tự vị trí nhỏ trước) | Không có combo → `"Voucher 960: chưa có combo phù hợp"`. `services` rỗng → dòng "chưa có combo phù hợp". Giá 0/âm không bao giờ xuất hiện trong dòng gợi ý. |
| `suggest_all` | `services` như trên, `vouchers: list[int]` | List dòng gợi ý theo thứ tự voucher + dòng cuối `"Có combo: <a>/<b> voucher"` | `vouchers` rỗng → chỉ `["Có combo: 0/0 voucher"]`. `services` rỗng → mỗi voucher một dòng "chưa có combo phù hợp", tổng `0/<số voucher>`. |

## 2. Quy trình bốn bước (Lesson 01)

1. **Lời giải vét cạn** (`find_combo_brute`): hai vòng lặp `i < j`, kiểm tra mọi cặp có giá dương, trả cặp đầu tiên đạt tổng `voucher`. Đúng tuyệt đối, dùng làm bản đối chiếu.
2. **Phần việc lặp thừa**: với mỗi `j`, vòng trong quét lại toàn bộ phần đứng trước chỉ để tìm một giá `voucher - prices[j]` đã biết trước. Việc "giá nào đã xuất hiện ở đâu" bị hỏi đi hỏi lại dù danh sách không đổi giữa các bước.
3. **Kỹ thuật chọn: bảng băm (từ điển) tra trước — ghi sau, duyệt một lượt.** Mỗi giá chỉ cần ghi vị trí đầu tiên vào từ điển một lần; ở mỗi vị trí sau đó chỉ tra `O(1)` xem phần bù `voucher - giá` đã có chưa.
   **Không chọn hai con trỏ** vì hai con trỏ bắt buộc xếp lại danh sách theo giá, mà đề bài yêu cầu giữ đúng thứ tự hiển thị của khách sạn (thứ tự quảng bá) và trả về chỉ số theo thứ tự gốc; xếp lại cũng tốn thêm `O(n log n)` và phá vị trí.
4. **Đối chiếu**: chạy cả hai hàm trên dữ liệu ngẫu nhiên (test `test_hai_ham_cung_hop_le_tren_400_bo_nho`) — hai hàm phải cùng kết luận `None`/không `None`; khi có cặp thì cặp của bản băm phải hợp lệ (đúng chỉ số, giá dương, đúng tổng).

## 3. Giải thuật find_combo_hash và lưu đồ

- **B1.** Tạo từ điển rỗng `seen` (giá → vị trí đầu tiên của giá đó).
- **B2.** Duyệt `j` từ 0 đến hết `prices`:
  - **B2a.** Nếu `prices[j] <= 0` (chưa có giá) → **bỏ qua**, sang vị trí kế tiếp.
  - **B2b.** Tính `need = voucher - prices[j]` (phần bù cần tìm).
  - **B2c.** **Tra trước**: nếu `need` có trong `seen` → trả `(seen[need], j)` (vị trí nhỏ đứng trước, nên `i < j` luôn đúng).
  - **B2d.** **Ghi sau**: nếu `prices[j]` chưa có trong `seen` → ghi `seen[prices[j]] = j` (giữ vị trí đầu tiên của giá đó; giá trùng sau này không ghi đè).
- **B3.** Duyệt hết mà không trả → trả `None`.

Lưu đồ:

```
        ┌─────────────┐
        │  seen = {}  │
        └──────┬──────┘
               ▼
   ┌───────────────────────┐
   │  j chạy qua prices    │◄─────────────┐
   └───────────┬───────────┘              │
               ▼                          │
      [giá <= 0?]───đúng─────────────────►│  (bỏ qua)
               │ đúng                     │
               ▼ sai                      │
        need = voucher - giá              │
               ▼                          │
      [need ∈ seen?]──đúng──► trả (seen[need], j)
               │ sai                      │
               ▼                          │
   [giá ∉ seen?]──đúng──► seen[giá] = j   │
               │                          │
               └──────────────────────────┘
               ▼
        hết danh sách → trả None
```

Tra trước (B2c) trước ghi sau (B2d) chính là chỗ loại trừ bẫy 1: khi chỉ có một dịch vụ 480, lúc xét nó thì `seen` chưa có 480 nên không tự ghép với chính mình.

## 4. Chạy tay voucher 730 và 500

Giá theo kịch bản: `[150, 320, 480, 0, 250, 600, 410, 250]`.

**Voucher 730**

| j | Giá | need | seen trước khi tra | Kết quả |
|---|---|---|---|---|
| 0 | 150 | 580 | `{}` | chưa có → ghi `{150: 0}` |
| 1 | 320 | 410 | `{150: 0}` | chưa có → ghi `{150: 0, 320: 1}` |
| 2 | 480 | 250 | `{150: 0, 320: 1}` | chưa có → ghi `..., 480: 2}` |
| 3 | 0 | — | — | bỏ qua (giá 0) |
| 4 | 250 | 480 | `{150: 0, 320: 1, 480: 2}` | **có 480 → trả (2, 4): "Spa + Tour nửa ngày (480 + 250)"** |

**Voucher 500**

| j | Giá | need | seen trước khi tra | Kết quả |
|---|---|---|---|---|
| 0 | 150 | 350 | `{}` | chưa có → ghi `{150: 0}` |
| 1 | 320 | 180 | `{150: 0}` | chưa có → ghi `{150: 0, 320: 1}` |
| 2 | 480 | 20 | `{150: 0, 320: 1}` | chưa có → ghi `..., 480: 2}` |
| 3 | 0 | — | — | bỏ qua (giá 0) |
| 4 | 250 | 250 | `{150: 0, 320: 1, 480: 2}` | chưa có 250 → ghi `..., 250: 4}` |
| 5 | 600 | -100 | `..., 250: 4}` | chưa có (−100) → ghi `..., 600: 5}` |
| 6 | 410 | 90 | `..., 600: 5}` | chưa có → ghi `..., 410: 6}` |
| 7 | 250 | 250 | `..., 250: 4}` | **có 250 (vị trí 4) → trả (4, 7): "Tour nửa ngày + Tour đêm (250 + 250)"** |

Khác biệt với vét cạn ở voucher 730: vét cạn gặp "Bữa tối + Massage chân" (320 + 410, cặp (1, 6)) trước; bản băm gặp "Spa + Tour nửa ngày" (480 + 250) trước vì dịch vụ thứ hai của nó (vị trí 4) đứng sớm hơn. Cả hai đều hợp lệ.

## 5. Bộ dữ liệu thử

| Đầu vào | Mong đợi (tính tay) | find_combo_brute | find_combo_hash |
|---|---|---|---|
| `prices=[150,320,480,0,250,600,410,250]`, voucher 730 | có combo (hai combo đều đúng) | `(1, 6)` (320+410) | `(2, 4)` (480+250) — khác cặp, đều hợp lệ (bẫy 4) |
| `prices=[150,320,480,0,250,600,410,250]`, voucher 150 | `None`: phần bù của 150 là 0 nhưng giá 0 bị bỏ qua (bẫy 2) | `None` ✓ |
| `prices=[480]`, voucher 960 | `None`: không ghép với chính nó (bẫy 1) | `None` ✓ | `None` ✓ |
| `prices=[250, 100, 250, 250]`, voucher 500 | `(0, 2)`: hai dịch vụ khác nhau cùng giá | `(0, 2)` ✓ | `(0, 2)` ✓ |
| `prices=[0, 0]`, voucher 0 | `None`: giá 0 không tham gia combo dù 0+0=0 (bẫy 2) | `None` ✓ | `None` ✓ |
| `prices=[]`, voucher 500 | `None`: khách sạn chưa có dịch vụ (bẫy 3) | `None` ✓ | `None` ✓ |
| `prices=[-50, 300, 250]`, voucher 250 | `None`: giá âm không tham gia, không có cặp khác (bẫy 2) | `None` ✓ | `None` ✓ |

Ngoài ra test tự động chạy thêm 400 bộ ngẫu nhiên để khẳng định hai hàm luôn cùng kết luận (bẫy 4) và 100.000 dịch vụ × 30 voucher trong dưới 2 giây (bẫy 5).

## 6. Độ phức tạp

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `find_combo_brute` | O(n²) | O(1) |
| `find_combo_hash` | O(n) — mỗi vị trí chỉ tra và ghi từ điển O(1) trung bình | O(n) — từ điển tối đa n mục |

Ước lượng số cặp vét cạn với n = 100.000: n·(n−1)/2 = 100.000 × 99.999 / 2 ≈ **4.999.950.000 cặp (~5 tỷ)**. Với 30 voucher thì ~150 tỷ phép so sánh — không thể chạy trong 2 giây. Bản băm chỉ làm 100.000 × 30 = 3 triệu bước tra/ghi, chạy trong khoảng một giây.
