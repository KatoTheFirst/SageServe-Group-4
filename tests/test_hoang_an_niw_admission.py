from collections import deque
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import simulator
from experiments.peak_correction import batch_admission
from experiments.peak_correction.hoang_an_niw import niw_admission

BLOOM, LLAMA = "bloom-176b", "llama2-70b"


def build(monkeypatch, cls, usage, heads, **kw):
    """usage[region][model] = bộ nhớ (%); heads[model][origin] = giờ đến của đầu hàng đợi."""
    router = cls(None, None, True, False, **kw)
    regions = {}
    for rid, per_model in enumerate(usage):
        cluster = Mock()
        cluster.get_max_memory.return_value = 100
        cluster.get_memory.side_effect = lambda name, per_model=per_model: per_model[name]
        regions[rid] = SimpleNamespace(region_id=rid, region_cluster=cluster,
                                       region_router=SimpleNamespace(model_endpoint_routers={BLOOM: None, LLAMA: None}))
        router.add_region(regions[rid])
    opp = {m: {o: deque([SimpleNamespace(model_type=m, arrival_timestamp=a, region_priority=list(regions))])
               for o, a in h.items()} for m, h in heads.items()}
    monkeypatch.setattr(simulator, "sim", SimpleNamespace(regions=regions, opp=opp, batch_prod={}))
    monkeypatch.setattr(simulator, "clock", lambda: 102)   # 102 % 3 == 0
    monkeypatch.setattr(simulator, "async_count", 0)
    monkeypatch.setattr(simulator, "schedule_event", Mock())
    return router, opp


def state(router, opp):
    return {m: {o: len(q) for o, q in qs.items()} for m, qs in opp.items()}, dict(router.releases)


@pytest.mark.parametrize("usage", [[80, 20, 20], [80, 80, 20], [80, 55, 20], [59, 20, 20], [80, 20, 49]])
def test_default_equals_lead_paced(monkeypatch, usage):
    per = [{BLOOM: u, LLAMA: 80} for u in usage]
    heads = {BLOOM: {0: 20, 1: 40}, LLAMA: {0: 10}}
    lead, lq = build(monkeypatch, batch_admission.BatchAdmissionRouter, per, heads, admission_mode="paced")
    lead.batch_tick()
    got = state(lead, lq)
    new, nq = build(monkeypatch, niw_admission.ModelSetAdmissionRouter, per, heads)
    new.batch_tick()
    assert state(new, nq) == got
    assert nq[LLAMA][0] and not new.releases_by_model.get(LLAMA)   # Llama-2 không bị chạm khi tắt


def test_llama_added_with_own_limits(monkeypatch):
    # Cả Bloom và Llama-2 ở vùng 0 cùng chờ chuyển sang vùng 2 (vùng 1 đầy): giới hạn nhận tính riêng từng mô hình.
    per = [{BLOOM: 80, LLAMA: 80}, {BLOOM: 80, LLAMA: 80}, {BLOOM: 20, LLAMA: 20}]
    heads = {BLOOM: {0: 20}, LLAMA: {0: 10}}
    router, opp = build(monkeypatch, niw_admission.ModelSetAdmissionRouter, per, heads, models=[BLOOM, LLAMA])
    router.batch_tick()
    assert not opp[BLOOM][0] and not opp[LLAMA][0]
    assert router.releases_by_model == {BLOOM: 1, LLAMA: 1}
    assert router.releases == {(0, 2): 2}


def test_llama_rules_age_and_thresholds(monkeypatch):
    # t = 102: đầu hàng phải đã chờ ≥ 30 s (đến ≤ 72); nguồn ≥ 60%; đích < 50%.
    for u_src, u_dst, arrival in [(80, 20, 72), (80, 20, 73), (60, 20, 10), (59, 20, 10), (80, 49, 10), (80, 50, 10)]:
        per = [{BLOOM: 20, LLAMA: u_src}, {BLOOM: 20, LLAMA: u_dst}]
        router, opp = build(monkeypatch, niw_admission.ModelSetAdmissionRouter, per, {LLAMA: {0: arrival}}, models=[LLAMA])
        router.batch_tick()
        assert (not opp[LLAMA][0]) == (u_src >= 60 and u_dst < 50 and arrival <= 72), (u_src, u_dst, arrival)


def test_paced_cadence_and_empty_models(monkeypatch):
    per = [{BLOOM: 80, LLAMA: 80}, {BLOOM: 20, LLAMA: 20}]
    router, opp = build(monkeypatch, niw_admission.ModelSetAdmissionRouter, per, {LLAMA: {0: 10}}, models=[LLAMA])
    monkeypatch.setattr(simulator, "clock", lambda: 100)    # 100 % 3 != 0: chưa tới nhịp
    router.batch_tick()
    assert opp[LLAMA][0]
    with pytest.raises(ValueError):
        niw_admission.ModelSetAdmissionRouter(None, None, True, False, models=[])
