"""Kiểm cấu hình hiệu lực của MỌI bài T48b (chỉ đọc): router.token_count, ltua.ratio_mode (bài LT-UA), CODE_COMMIT.
Đọc .hydra/config.yaml (cấu hình đã gộp mặc định + override) và sage_env.txt (run.py ghi lúc chạy).
Mong đợi: prompt1 / e / 421cdcd; 4 bài `lt` dùng lại (t48b_bac2): ff29fe6 (code mô phỏng trùng 421cdcd, D47).
Dùng (cwd = repo): python experiments/t48b/kiem_cau_hinh_t48b.py"""
import os, re, sys

GOC = {"E:/SageServe_results_t48b/full": "421cdcd", "E:/SageServe_results_t48b/t48b_bac2": "ff29fe6",
       "E:/SageServe_results_t48b/kiem_tai_lap": "421cdcd"}


def doc(run):
    cfg = open(f"{run}/.hydra/config.yaml", encoding="utf-8").read()
    env = dict(l.split("=", 1) for l in open(f"{run}/sage_env.txt", encoding="utf-8").read().split() if "=" in l)
    tc = re.search(r"^\s*token_count:\s*(\S+)", cfg, re.M)
    rm = re.search(r"^\s*ratio_mode:\s*(\S+)", cfg, re.M)
    return tc and tc.group(1), rm and rm.group(1), env.get("CODE_COMMIT", "")[:7]


assert re.search(r"^\s*token_count:\s*(\S+)", "router:\n  token_count: prompt1\n", re.M).group(1) == "prompt1"
runs, sai = [], []
for goc, ma in GOC.items():
    for d, ds, fs in os.walk(goc):
        ds[:] = sorted(x for x in ds if not x.startswith("_"))        # bỏ _phan_tich, _DUYET_XOA_…
        if "sage_env.txt" in fs:
            ds[:] = []
            run = d.replace("\\", "/")
            tc, rm, cc = doc(run)
            ltua = "/lt_ua" in run
            ok = tc == "prompt1" and cc == ma and (rm == "e" if ltua else True)
            runs.append((run, tc, rm if ltua else "–", cc))
            if not ok:
                sai.append((run, tc, rm, cc, ma))
for r in runs:
    print(" | ".join(map(str, r)))
print(f"TỔNG: {len(runs)} bài ({sum(1 for r in runs if '/lt_ua' in r[0])} bài LT-UA); sai: {len(sai)}")
for s in sai:
    print("  SAI:", s)
sys.exit(1 if sai else 0)
