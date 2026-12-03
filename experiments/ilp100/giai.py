"""D43: giải 1 bài ILP 20×20×5 bằng optimizer.Optimizer của worktree (gapRel 1e-4, timeLimit 300 như main 9a5f494).
Sinh bài như bench_ilp.py: random.seed(seed), rút model_tps, gpu_cost, startup_cost, rồi `luot` lượt (n, peak); lấy lượt cuối.
Chỉ đọc thêm log CBC (logPath do Optimizer tự đặt) để ghi trạng thái, cận dưới, gap. In 1 dòng JSON.
Dùng: python giai.py <repo> <seed> <luot>"""
import json
import random
import re
import sys
import time

REPO, SEED, LUOT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
sys.path.insert(0, REPO)
import optimizer  # noqa: E402

L, R, G = 20, 20, 5
INFO = {}
GOC = optimizer.PULP_CBC_CMD


class CbcDoc(GOC):
    def actualSolve(self, lp, **kw):
        r = super().actualSolve(lp, **kw)
        with open(self.optionsDict["logPath"], encoding="utf-8", errors="replace") as f:
            s = f.read()
        INFO["sol_status"] = lp.sol_status
        for k, pat in [("result", r"Result - (.*)"), ("obj", r"Objective value:\s*(\S+)"), ("bound", r"Lower bound:\s*(\S+)"),
                       ("gap", r"Gap:\s*(\S+)"), ("cbc_s", r"Total time \(CPU seconds\):\s*(\S+)")]:
            m = re.search(pat, s)
            if m:
                INFO[k] = m.group(1).strip()
        return r


optimizer.PULP_CBC_CMD = CbcDoc
random.seed(SEED)
tham = dict(model_tps=[[random.uniform(3e5, 2e6) for _ in range(G)] for _ in range(L)], gpu_cost=[10 * (j + 1) for j in range(G)],
            startup_cost=[[10 * (j + 1) / 6 for j in range(G)] for _ in range(L)], epsilon=0.9)
for _ in range(LUOT):
    n = [[[random.randint(2, 20) for _ in range(G)] for _ in range(R)] for _ in range(L)]
    peak = [[random.uniform(1e6, 2e7) for _ in range(R)] for _ in range(L)]
t = time.perf_counter()
k = optimizer.Optimizer(L, R, G, **tham).solve(n, peak, [1.1 * sum(p) for p in peak])
tg = time.perf_counter() - t
print(json.dumps({"seed": SEED, "luot": LUOT, "tg": tg, "status": k.status, "obj": k.objective_value, "tong_delta": k.total_delta(), **INFO},
                 ensure_ascii=False), flush=True)
