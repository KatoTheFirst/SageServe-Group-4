"""Kiểm mọi chuỗi so sánh giữa các số hiển thị trong nháp (x ≥ y, x > y, x < y, x ≤ y, x = y; chuỗi nhiều vế).
Chỉ đọc số đã in trong chữ (dấu phẩy thập phân, dấu chấm hàng nghìn, dấu − U+2212). Dùng: python kiem_chuoi.py <tệp.md>..."""
import re, sys

SO = r"[−+-]?\d{1,3}(?:\.\d{3})+(?:,\d+)?|[−+-]?\d+(?:,\d+)?"
OP = r"\s*%?\s*(?:[a-zA-ZÀ-ỹ_\-]+\s+)?(≥|>|<|≤|=)\s*(?:[a-zA-ZÀ-ỹ_\-]+\s+)?"   # cho phép một nhãn trước số (LT-U 7,1 ≥ LT-UA 7,2)
CHUOI = re.compile(rf"({SO})((?:{OP}(?:{SO}))+)")
VE = re.compile(rf"{OP}({SO})")


def gia_tri(s):
    return float(s.replace("−", "-").replace(".", "").replace(",", "."))


def dung(a, op, b):
    return {"≥": a >= b, ">": a > b, "<": a < b, "≤": a <= b, "=": a == b}[op]


def kiem(text):
    loi, dem = [], 0
    for m in CHUOI.finditer(text):
        a = gia_tri(m.group(1))
        for v in VE.finditer(m.group(2)):
            b = gia_tri(v.group(2))
            dem += 1
            if not dung(a, v.group(1), b):
                loi.append(text[max(0, m.start() - 60):m.end() + 10].replace("\n", " "))
            a = b
    return dem, loi


assert kiem("tổng LT-I 12,9 ≥ LT-U 7,1 ≥ LT-UA 7,2%")[1] and not kiem("17,0 ≥ 15,3 ≥ 15,3%")[1]   # tự kiểm
assert not kiem("A 1.234 > 999,5")[1]
if __name__ == "__main__":
    for f in sys.argv[1:]:
        d, l = kiem(open(f, encoding="utf-8").read())
        print(f"{f}: {d} phép so, {len(l)} sai")
        for x in l:
            print("  -", x)
