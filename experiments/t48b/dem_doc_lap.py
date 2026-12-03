"""Đếm lại độc lập sự kiện co giãn do luật tỉ lệ LT-UA, từ run.log thô (không dùng _dem_lai, phan_tich_ltua, pham_vi_ltua).
Cách khác với _dem_lai: đi theo dòng LTUA_RATIO up/down (không theo SCALE_EVENT), dùng regex; một dòng là một sự kiện
khi có SCALE_EVENT cùng chuỗi thời điểm, cùng vùng, cùng mô hình VÀ cùng hướng; bỏ giờ 0 (t < 3600).
Báo thêm số dòng up/down không ra SCALE_EVENT (lần thử thất bại) và số SCALE_EVENT cùng khóa bị trùng (kiểm 1–1).
Dùng: python experiments/t48b/dem_doc_lap.py E:/SageServe_t48b_view E:/SageServe_results_t48b/full/_phan_tich/dem_doc_lap_t48b.json <họ>..."""
import json, re, sys
from collections import Counter

V, OUT, HO = sys.argv[1], sys.argv[2], sys.argv[3:]
RX_S = re.compile(r"SCALE_EVENT,([\d.]+),([^,]+),([^,]+),[^,]+,(up|down),")
RX_L = re.compile(r"LTUA_RATIO,([\d.]+),([^,]+),([^,]+),[^,]*,[^,]*,(up|down)\s*$", re.M)
kq = {}
for ho in HO:
    txt = open(f"{V}/{ho}/lt_ua/run.log", encoding="utf-8", errors="ignore").read()
    se = Counter(m.groups() for m in RX_S.finditer(txt))
    ev, hong = Counter(), Counter()
    for t, v, m, h in (x.groups() for x in RX_L.finditer(txt)):
        if float(t) < 3600:
            continue
        (ev if se[(t, v, m, h)] else hong)[m] += 1
    trung = sum(1 for k, n in se.items() if n > 1)
    kq[ho] = {"su_kien": dict(ev), "thu_khong_ra": dict(hong), "khoa_scale_event_trung": trung}
    print(ho, dict(ev), "| thử không ra:", sum(hong.values()), "| khóa trùng:", trung)
json.dump(kq, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
assert re.match(RX_L, "LTUA_RATIO,4000.1,eastus,llama2-70b,0,6.2,up") and not RX_L.search("LTUA_RATIO,4000.1,eastus,m,0,None,hold")
assert len(RX_L.findall("a LTUA_RATIO,4000.1,e,m,0,6.2,up\nb LTUA_RATIO,4001,e,m,0,0.1,down\n")) == 2   # nhiều dòng (lỗi thiếu re.M 03/12)
