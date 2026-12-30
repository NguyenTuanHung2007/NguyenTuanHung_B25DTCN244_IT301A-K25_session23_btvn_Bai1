"""Gợi ý combo hai dịch vụ dùng hết voucher trên iVIVU: vét cạn để đối chiếu, bảng băm để chạy thật."""


def clean_prices(services):
    """Có sẵn. Trả list giá theo đúng thứ tự của services (mỗi phần tử là bộ (tên, giá))."""
    return [price for name, price in services]


def find_combo_brute(prices, voucher):
    """Vét cạn: trả (i, j) đầu tiên với i < j, hai giá đều lớn hơn 0 và tổng bằng voucher; không có thì None."""
    for i in range(len(prices)):
        if prices[i] <= 0:  # bỏ qua dịch vụ chưa có giá (0 hoặc âm)
            continue
        for j in range(i + 1, len(prices)):
            if prices[j] <= 0:  # bỏ qua dịch vụ chưa có giá (0 hoặc âm)
                continue
            if prices[i] + prices[j] == voucher:
                return (i, j)
    return None


def find_combo_hash(prices, voucher):
    """Duyệt một lượt với từ điển: trả (i, j) với i < j, hai giá đều lớn hơn 0 và tổng bằng voucher; không có thì None."""
    seen = {}  # giá -> vị trí đầu tiên xuất hiện giá đó
    for j, price in enumerate(prices):
        if price <= 0:  # bỏ qua dịch vụ chưa có giá (0 hoặc âm)
            continue
        need = voucher - price
        if need in seen:  # tra: đã có dịch vụ khớp tổng voucher
            return (seen[need], j)
        if price not in seen:  # ghi: giữ vị trí đầu tiên của mỗi giá
            seen[price] = j
    return None


def suggest(services, voucher):
    """Dòng gợi ý cho một voucher: "Voucher 730: Spa + Tour nửa ngày (480 + 250)" hoặc "Voucher 960: chưa có combo phù hợp"."""
    pair = find_combo_hash(clean_prices(services), voucher)
    if pair is None:
        return "Voucher %d: chưa có combo phù hợp" % voucher
    i, j = pair
    name_i, price_i = services[i]
    name_j, price_j = services[j]
    return "Voucher %d: %s + %s (%d + %d)" % (voucher, name_i, name_j, price_i, price_j)


def suggest_all(services, vouchers):
    """List dòng gợi ý cho từng voucher, thêm một dòng tổng "Có combo: <a>/<b> voucher"."""
    lines = [suggest(services, voucher) for voucher in vouchers]
    count = sum(1 for line in lines if "chưa có combo" not in line)
    lines.append("Có combo: %d/%d voucher" % (count, len(vouchers)))
    return lines


if __name__ == "__main__":
    services = [("Đưa đón sân bay", 150), ("Bữa tối", 320), ("Spa", 480), ("Thuê xe máy", 0),
                ("Tour nửa ngày", 250), ("Bữa tối trên du thuyền", 600), ("Massage chân", 410), ("Tour đêm", 250)]
    for line in suggest_all(services, [730, 500, 960, 150, 1080]):
        print(line)
    print(suggest_all([], [500]))
