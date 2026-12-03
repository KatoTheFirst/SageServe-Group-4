"""Kiểm số trong các câu tóm tắt NHOM_A.md mục 6 với pham_vi.json (chỉ đọc). Dùng: python kiem_muc6.py <NHOM_A.md> <pham_vi.json>"""
import json, sys
p, J = sys.argv[1:3]
# kiểm số trong các câu trên từ pham_vi.json
k = json.load(open(J, encoding="utf-8"))
L3, L8 = "llama3.2-3b", "llama3.1-8b"
med = lambda b: k[b]["lt_ua"]["log"][L3]["trung_vi_ratio"]
chinh = ["burst/lt_ua", "h100/lt_ua", "lt/lt_ua", "niw1/lt_ua", "niw9/lt_ua", "scale5/lt_ua", "theta177/lt_ua", "week/lt_ua"] + [b for b in k if b.startswith("sens/")]
m = [med(b) for b in chinh]
assert round(min(m), 2) == 0.00 and round(max(m), 2) == 0.20, (min(m), max(m))
assert round(med("nov2024/lt_ua"), 2) == 0.42 and round(med("sens2/burst_in/lt_ua"), 2) == 0.40
assert round(med("sens2/burst_out/lt_ua_nodown"), 2) == 0.79 and round(med("sens2/burst_in/lt_ua_nodown"), 2) == 10.46
ngay = ["burst/lt_ua", "h100/lt_ua", "lt/lt_ua", "niw1/lt_ua", "niw9/lt_ua", "nov2024/lt_ua", "scale5/lt_ua", "theta177/lt_ua"]
d = [k[b]["lt_ua"]["ih"][L3]["ih"] - k[b]["ref"]["ih"][L3]["ih"] for b in ngay if k[b]["doi_chung"] == "lt_u"]
assert min(d) == 4.0 and max(d) == 36.75, d
co_ltu = [b for b in k if k[b]["doi_chung"] == "lt_u"]
assert len(co_ltu) == 17 and sum(k[b]["lt_ua"]["log"][L8]["su_kien"] == 0 for b in co_ltu) == 11
assert all(k[b]["ref"]["log"][L3]["su_kien"] == 0 for b in co_ltu)          # LT-U: 3B 0 sự kiện
assert [b for b in k if k[b]["lt_ua"]["log"][L3]["su_kien"] == 0] == ["oracle_smooth/nov2024/lt_ua"]
assert k["lt/lt_ua"]["lt_ua"]["log"][L3]["su_kien_ltua"] == 212 and k["week/lt_ua"]["lt_ua"]["log"][L3]["su_kien_ltua"] == 2305 and k["lt/lt_ua"]["lt_ua"]["log"][L3]["su_kien"] == 250
assert k["week/lt_ua"]["lt_ua"]["log"][L3]["su_kien"] == 2610 and k["sens2/burst_in/lt_ua"]["lt_ua"]["log"][L8]["su_kien"] == 114
assert k["week/lt_ua"]["lt_ua"]["log"][L8]["su_kien"] == 40 and k["nov2024/lt_ua"]["lt_ua"]["ih"][L3]["ih"] - 139.5 == 4.0
s8 = [k[b]["lt_ua"]["log"][L8]["trung_vi_ratio"] for b in ["burst/lt_ua", "h100/lt_ua", "lt/lt_ua", "niw1/lt_ua", "niw9/lt_ua", "nov2024/lt_ua", "scale5/lt_ua", "theta177/lt_ua", "week/lt_ua", "oracle/lt/lt_ua", "oracle_smooth/lt/lt_ua"]]
assert round(min(s8), 2) == 0.42 and round(max(s8), 2) == 0.50, s8
se = [k[b]["lt_ua"]["ih"][L3]["ih"] for b in k if b.startswith("sens/")]
assert min(se) == 16.75 and max(se) == 30.5 and all(k[b]["ref"]["ih"][L3]["ih"] == 13.5 for b in k if b.startswith("sens/") and k[b]["doi_chung"])
b3 = k["sens2/burst_in/lt_ua"]["lt_ua"]["ih"]
assert b3[L3]["ih"] == 36.75 and b3[L8]["ih"] == 50.5
import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from _dem_lai import dem_lai
for _b in ("lt/lt_ua", "week/lt_ua", "nov2024/lt_ua", "sens/base/lt_ua", "oracle/lt/lt_ua"):
    _d = dem_lai(f"E:/SageServe_t48_view/{_b}/run.log")
    for _m in (L3, L8):
        assert _d.get(f"{_m}|ltua_up", 0) + _d.get(f"{_m}|ltua_down", 0) == k[_b]["lt_ua"]["log"][_m]["su_kien_ltua"], (_b, _m)   # đếm lại độc lập
t = open(p, encoding='utf-8').read()
for c in ['0,00–0,20', '0,42, `sens2/burst_in` 0,40', '0,79 và 10,46', '4,0–36,75 IH (`lt`: 176,25 so 139,5)', '1284,25 so 1003,5', '11/17 bài', '114, `week` 40', '16,75–30,5 IH so Reactive 13,5', '`lt` 212/250, `week` 2305/2610', 'tỉ lệ thấp nhất 0,38', 'cao nhất 1,00']:
    assert c in t, c
print("ok: mọi số trong câu mục 6 khớp pham_vi.json")
