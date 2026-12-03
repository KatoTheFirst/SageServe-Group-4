"""Đếm lại độc lập (vòng lặp từng dòng, không pandas) số SCALE_EVENT sau giờ 0 do luật tỉ lệ LT-UA (cùng t, vùng, mô hình với dòng LTUA_RATIO up/down)."""


def dem_lai(run_log):
    ev, khoa = [], set()
    for line in open(run_log, encoding="utf-8", errors="ignore"):
        if "SCALE_EVENT," in line:
            f = line.strip().split("SCALE_EVENT,", 1)[1].split(",")
            if float(f[0]) >= 3600:
                ev.append((f[0], f[1], f[2], f[4]))
        elif "LTUA_RATIO," in line:
            f = line.strip().split("LTUA_RATIO,", 1)[1].split(",")
            if f[-1] in ("up", "down"):
                khoa.add((f[0], f[1], f[2]))
    out = {}
    for t, v, m, h in ev:
        k = f"{m}|{'ltua' if (t, v, m) in khoa else 'request'}_{h}"
        out[k] = out.get(k, 0) + 1
    return out
