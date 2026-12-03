"""Dựng E:/SageServe_t48b_view: junction theo đúng cấu trúc E:/SageServe_t48_view, đích đổi sang kết quả T48b.
t48m → E:/SageServe_results_t48b/full; E:/SageServe_results_t48m (sens, sens2) → E:/SageServe_results_t48b/full; t48_d40/lt → bậc 2 (dùng lại).
Ghi danh sách junction ra E:/SageServe_results_t48b/junction_view_t48b.txt (gỡ bằng cmd /c rmdir). Junction được phép trỏ tới thư mục chưa có."""
import os, subprocess

V_CU, V_MOI = "E:/SageServe_t48_view", "E:/SageServe_t48b_view"
DOI = [("D:/SageServe_results/t48_d40/lt/", "E:/SageServe_results_t48b/t48b_bac2/"),
       ("D:/SageServe_results/t48m/", "E:/SageServe_results_t48b/full/"),
       ("E:/SageServe_results_t48m/", "E:/SageServe_results_t48b/full/")]
ds = []
for d, _, fs in os.walk(V_CU):
    if "run.log" in fs:
        rel = os.path.relpath(d, V_CU).replace("\\", "/")
        dich = os.path.realpath(d).replace("\\", "/")
        moi = next((dich.replace(a, b, 1) for a, b in DOI if dich.startswith(a)), None)
        assert moi, (rel, dich)
        ds.append((rel, moi))
assert not os.path.exists(V_MOI), V_MOI
for rel, moi in ds:
    link = f"{V_MOI}/{rel}"
    os.makedirs(os.path.dirname(link), exist_ok=True)
    subprocess.run(["cmd", "/c", "mklink", "/J", link.replace("/", "\\"), moi.replace("/", "\\")], check=True, capture_output=True)
open("E:/SageServe_results_t48b/junction_view_t48b.txt", "w", encoding="utf-8").write(
    "\n".join(f"{V_MOI}/{r}\t{m}" for r, m in ds) + "\n")
print(len(ds), "junction; ví dụ:", ds[0], ds[-1])
