"""LT-UA (E) trên mọi họ, T48 so với T48b (chỉ đọc).
- Sự kiện co giãn do luật tỉ lệ LT-UA sau giờ 0, theo mô hình: _dem_lai.dem_lai (SCALE_EVENT cùng t, vùng, mô hình với LTUA_RATIO up/down).
- IH LT-UA so với LT-U (Llama-2, tổng; bỏ giờ 0) cho các họ 1 ngày/1 tuần: analyze_s4.analyze (cùng cách sinh_phan_tich).
Dùng (cwd = repo): python experiments/t48b/ltua_moi_ho.py E:/SageServe_results_t48b/full/_phan_tich/ltua_moi_ho.json
Bản nhìn T48b dựng bằng experiments/t48b/dung_view.py."""
import json, os, sys
sys.path.insert(0, ".")
sys.path.insert(0, "experiments/t48b")
from analyze_s4 import analyze  # noqa: E402
from dem_lai import dem_lai  # noqa: E402

VIEW = {"T48": "E:/SageServe_t48_view", "T48b": "E:/SageServe_t48b_view"}
HO_IH = ["lt", "oracle/lt", "oracle_smooth/lt", "nov2024", "oracle/nov2024", "oracle_smooth/nov2024",
         "burst", "h100", "niw9", "niw1", "scale5", "theta177", "week"]
HO_SENS = [f"sens/{x}" for x in ("base", "b7", "b13", "eps70", "eps100", "flat", "spike", "r50", "r150", "su300", "su1200", "thm30", "thp30")] + \
          [f"sens2/{x}" for x in ("burst_in", "burst_out", "h100")]
L2 = "llama2-70b"
kq = {}
for p, V in VIEW.items():
    for ho in HO_IH + HO_SENS:
        r = {}
        log = f"{V}/{ho}/lt_ua/run.log"
        if os.path.exists(log):
            d = dem_lai(log)
            ms = sorted({k.split("|")[0] for k in d})
            r["su_kien"] = {m: sum(v for k, v in d.items() if k.startswith(f"{m}|ltua_")) for m in ms}
        if ho in HO_IH and all(os.path.isdir(f"{V}/{ho}/{s}") for s in ("lt_u", "lt_ua")):
            ih = {s: analyze(f"{V}/{ho}/{s}", 1)[0].instance_hours for s in ("lt_u", "lt_ua")}
            r["ih"] = {s: {"llama2": float(ih[s][L2]), "tong": float(ih[s].sum())} for s in ih}
        kq[f"{p}|{ho}"] = r
json.dump(kq, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for ho in HO_IH + HO_SENS:
    a, b = kq.get(f"T48|{ho}", {}), kq.get(f"T48b|{ho}", {})
    sk = lambda r: sum(r.get("su_kien", {}).values()) if "su_kien" in r else None
    print(ho, "| sự kiện T48 → T48b:", sk(a), "→", sk(b), b.get("su_kien"),
          "| IH Llama-2 UA−U T48 / T48b:", *(round(r["ih"]["lt_ua"]["llama2"] - r["ih"]["lt_u"]["llama2"], 2) if "ih" in r else None for r in (a, b)))
