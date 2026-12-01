"""D45 (vòng 2, phương án E): tỉ lệ tải IW cộng dồn từ đầu cửa sổ 20 phút / dự báo cộng dồn cùng đoạn; None = không đánh giá."""
from collections import deque
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd

import arbiter
import model_endpoint_router as M

H = 7 * 3600                       # một giờ bất kỳ; cửa sổ LT-UA = [H + 2400, H + 3600)
S0 = H + 3600 - arbiter.LTUA_WINDOW


def endpoint(monkeypatch, now):
    monkeypatch.setattr(M, "clock", lambda: now[0])
    ep = object.__new__(M.RoundRobin)
    ep.recent_tokens, ep.recent_token_sum = deque(), 0
    ep.iw_window_start, ep.iw_window_count, ep.iw_window_sum, ep.iw_total_count, ep.iw_total_sum = None, 0, 0, 0, 0
    ep.model_name = "m"
    return ep


def arb(monkeypatch, now, forecast):
    monkeypatch.setattr(arbiter, "clock", lambda: now[0])
    monkeypatch.setattr(arbiter, "LTUA_RATIO_MODE", "e")
    a = object.__new__(arbiter.GlobalArbiterARIMAChecking)
    a.arima_forecast = {"m": pd.Series(forecast)}
    return a


def feed(ep, now, times, size):
    for t in times:
        now[0] = t
        ep.record_iw_tokens(size)


def test_cua_so_khop_hang_so():
    assert M.LTUA_WINDOW == arbiter.LTUA_WINDOW


def test_tai_deu_du_bao_dung_ra_1(monkeypatch):
    # (i) 10 request/phút, prompt 100 đều; dự báo đúng 1000 token/phút → tỉ lệ = 1 tại mọi thời điểm đánh giá trên biên request
    now = [0.0]
    ep = endpoint(monkeypatch, now)
    a = arb(monkeypatch, now, {60 * m: 1000.0 for m in range(H // 60 - 60, H // 60 + 61)})
    times = [S0 + 6 * k for k in range(200)]                     # 6 s/request trong cả cửa sổ
    for k, t in enumerate(times):
        feed(ep, now, [t], 100)
        if t - S0 >= 60 and k % 7 == 0:
            r = a.ratio_between_arima_and_actual(ep)
            assert r is not None and abs(r - (k + 1) * 100 / ((t - S0) / 60 * 1000)) < 1e-9
            assert 0.9 <= r <= 1.1


def test_cua_so_vat_hai_phut(monkeypatch):
    # (ii) dự báo phút đầu 600, phút sau 1200; t = S0 + 90 s → dự báo đoạn = 600 + 0,5·1200 = 1200
    now = [0.0]
    ep = endpoint(monkeypatch, now)
    a = arb(monkeypatch, now, {S0: 600.0, S0 + 60: 1200.0})
    feed(ep, now, [S0 + 5 * k for k in range(18)], 100)          # 18 request × 100 = 1800 trong [S0, S0 + 85]
    now[0] = S0 + 90
    assert abs(a.ratio_between_arima_and_actual(ep) - 1800 / 1200) < 1e-12


def test_du_bao_0_khong_danh_gia_khong_tang_may(monkeypatch):
    # (iii) dự báo 0 → None; scale() không tăng máy (legacy sẽ ra inf và tăng)
    now = [0.0]
    ep = endpoint(monkeypatch, now)
    a = arb(monkeypatch, now, {})
    feed(ep, now, [S0 + k for k in range(10)], 100)
    now[0] = S0 + 300
    assert a.ratio_between_arima_and_actual(ep) is None
    calls = []
    monkeypatch.setattr(arbiter.GlobalAribiterMemoryUtilizationScaling, "scale", lambda self, e: calls.append("lt_u"))
    a.changes, a.next_scale_time = {"m": 0}, {"m": 0}
    a._can_scale = lambda e: True
    a._scale_up = lambda e, trigger: calls.append("up")
    a._scale_down = lambda e, trigger: calls.append("down")
    a.log_ltua = lambda *x: calls.append(("log", x[-1]))
    a.log_state = lambda *x: None
    a.memory_utilization = lambda e: 0
    a.scale(ep)
    assert "up" not in calls and "down" not in calls and ("log", "hold") in calls


def test_doan_ngan_va_it_request(monkeypatch):
    # (iv) đoạn < 60 s → None; (v) < 5 request → None; đủ 5 → có tỉ lệ
    now = [0.0]
    ep = endpoint(monkeypatch, now)
    a = arb(monkeypatch, now, {60 * m: 1000.0 for m in range(S0 // 60 - 5, S0 // 60 + 25)})
    feed(ep, now, [S0 + 1, S0 + 2, S0 + 3, S0 + 4], 100)
    now[0] = S0 + 59
    assert a.ratio_between_arima_and_actual(ep) is None           # đoạn 59 s
    now[0] = S0 + 61
    assert a.ratio_between_arima_and_actual(ep) is None           # 4 request
    feed(ep, now, [S0 + 61], 100)
    assert a.ratio_between_arima_and_actual(ep) is not None       # 5 request, dự báo 1016,7 / 100 ≥ 5


def test_cua_so_moi_dat_lai_dem(monkeypatch):
    now = [0.0]
    ep = endpoint(monkeypatch, now)
    feed(ep, now, [S0 + 10, S0 + 20], 100)
    assert ep.iw_tokens_since(S0) == (2, 200)
    assert ep.iw_tokens_since(S0 + 3600) == (0, 0)                # cửa sổ giờ sau chưa có request
    feed(ep, now, [S0 + 3600 + 1], 50)
    assert ep.iw_tokens_since(S0 + 3600) == (1, 50) and ep.iw_mean_prompt() == 250 / 3
    feed(ep, now, [H + 3600 + 100], 70)                           # ngoài cửa sổ: chỉ vào tổng
    assert ep.iw_tokens_since(S0 + 3600) == (1, 50) and ep.iw_total_count == 4


def test_phat_lai_oracle_tai_thua(monkeypatch):
    # (vi) phát lại oracle trên trace nhỏ cố định: tải Poisson thưa (~2 request/phút), prompt ngẫu nhiên, dự báo = TPM thật.
    # Tiêu chí 1 của D45: trung vị ∈ [0,9; 1,1] và ≤ 1% đánh giá ≥ 5× hoặc ≤ 0,5×; legacy (T48) trượt trên cùng dữ liệu.
    rng = np.random.default_rng(0)
    arr = np.sort(rng.uniform(0, 24 * 3600, rng.poisson(2 * 24 * 60)))
    size = rng.integers(200, 3000, len(arr)).astype(float)
    tpm = pd.Series(size).groupby((arr // 60).astype(int)).sum()
    forecast = {60 * m: float(tpm.get(m, 0.0)) for m in range(24 * 60 + 1)}
    out = {}
    for mode in ("e", "legacy"):
        now = [0.0]
        ep = endpoint(monkeypatch, now)
        a = arb(monkeypatch, now, forecast)
        monkeypatch.setattr(arbiter, "LTUA_RATIO_MODE", mode)
        r = []
        for t, s in zip(arr, size):
            now[0] = t
            ep.record_iw_tokens(s)
            if t % 3600 >= 3600 - arbiter.LTUA_WINDOW:
                x = a.ratio_between_arima_and_actual(ep)
                if x is not None:
                    r.append(x)
        r = np.array(r)
        out[mode] = (np.median(r), np.mean((r >= 5) | (r <= 0.5)), len(r))
    med, ext, n = out["e"]
    assert n > 100 and 0.9 <= med <= 1.1 and ext <= 0.01, out
    assert out["legacy"][1] > 0.01, out                           # cách so T48 trượt trên cùng dữ liệu
