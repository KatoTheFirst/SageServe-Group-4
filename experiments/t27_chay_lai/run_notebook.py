"""Chạy toàn bộ ô code của một notebook (bản COPY) và ghi output vào chính file đó, không cần jupyter/nbconvert.
Dùng: python -I run_notebook.py <notebook.ipynb>   (chạy trong thư mục chứa notebook)
display(...) in ra dạng chữ; hình matplotlib lưu thành <notebook>_hinh<N>.png và ghi đường dẫn vào output."""
import contextlib, io, json, os, sys, traceback
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding="utf-8")
path = sys.argv[1]
nb = json.load(open(path, encoding="utf-8"))
sys.path.insert(0, os.getcwd())
fig_no = [0]


def _show(*a, **k):
    fig_no[0] += 1
    name = f"{os.path.splitext(os.path.basename(path))[0]}_hinh{fig_no[0]}.png"
    plt.savefig(name, dpi=120, bbox_inches="tight"); plt.close("all")
    print(f"[hình đã lưu: {name}]")


def _display(*objs):
    for o in objs:
        print(o.to_string() if hasattr(o, "to_string") else o)


plt.show = _show
env = {"__name__": "__main__", "display": _display}
n = 0
for cell in nb["cells"]:
    if cell["cell_type"] != "code":
        continue
    n += 1
    buf = io.StringIO()
    err = None
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            exec(compile("".join(cell["source"]), f"<ô {n}>", "exec"), env)
        except Exception:
            err = traceback.format_exc()
    cell["execution_count"] = n
    cell["outputs"] = [{"output_type": "stream", "name": "stdout", "text": buf.getvalue()}]
    if err:
        cell["outputs"].append({"output_type": "error", "ename": "Error", "evalue": err.splitlines()[-1], "traceback": err.splitlines()})
        print(f"Ô {n} LỖI:\n{err}")
        break
    print(f"Ô {n} xong")
json.dump(nb, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
