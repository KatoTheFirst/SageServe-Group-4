from collections import deque
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import pandas as pd

from experiments.peak_correction import batch_admission
from experiments.peak_correction.admission_peak import niw_elapsed
import simulator


MODEL = "bloom-176b"


def setup_router(monkeypatch, mode, usage, heads):
    router = batch_admission.BatchAdmissionRouter(None, None, True, False, admission_mode=mode)
    regions = {}
    for region_id, utilization in enumerate(usage):
        cluster = Mock()
        cluster.get_max_memory.return_value = 100
        cluster.get_memory.return_value = utilization
        region = SimpleNamespace(region_id=region_id, region_cluster=cluster,
                                 region_router=SimpleNamespace(model_endpoint_routers={MODEL: None}))
        regions[region_id] = region
        router.add_region(region)
    queues = {}
    for origin, arrival in heads.items():
        request = SimpleNamespace(model_type=MODEL, arrival_timestamp=arrival,
                                  region_priority=list(regions))
        queues[origin] = deque([request])
    monkeypatch.setattr(simulator, "sim", SimpleNamespace(regions=regions, opp={MODEL: queues}, batch_prod={}))
    monkeypatch.setattr(simulator, "clock", lambda: 100)
    monkeypatch.setattr(simulator, "async_count", 0)
    monkeypatch.setattr(simulator, "schedule_event", Mock())
    return router, queues


@pytest.mark.parametrize(("ready", "memory", "age", "expected"), [
    (3, 65, 45, 1), (4, 74, 60, 1), (5, 65, 60, 0), (3, 75, 60, 0),
    (3, 59, 60, 0), (3, 65, 44, 0),
])
def test_llama_extra_local_intake(monkeypatch, ready, memory, age, expected):
    router, _ = setup_router(monkeypatch, "admit_paced_hybrid", [memory], {})
    model = "llama2-70b"
    region = simulator.sim.regions[0]
    region.region_router.model_endpoint_routers[model] = SimpleNamespace(instance_counts=lambda: (ready, 0))
    simulator.sim.opp[model] = {0: deque([SimpleNamespace(arrival_timestamp=100-age)])}
    feed = Mock()
    monkeypatch.setattr(simulator, "feed_async_helper", feed)
    router.batch_tick()
    assert feed.call_count == expected
    if expected:
        feed.assert_called_once_with(region, model)


@pytest.mark.parametrize(("utilization", "arrival", "expected"), [
    (59, 70, False), (60, 70, True), (66, 70, True), (67, 70, False),
    (60, 71, False), (60, 101, False),
])
def test_local_extra_release_requires_age_and_available_headroom(monkeypatch, utilization, arrival, expected):
    router, queues = setup_router(monkeypatch, "local", [utilization], {0: arrival})
    simulator.sim.global_router = Mock()
    queues[0][0].priority_at = lambda now: 1
    router.batch_tick()
    assert simulator.sim.global_router.request_arrival.call_count == int(expected)
    assert router.releases[0, 0] == int(expected)
    assert simulator.async_count == int(expected)
    simulator.schedule_event.assert_called_once_with(1, router.batch_tick)


def test_remote_sends_only_oldest_origin_to_same_idle_target_and_accounts_for_delay(monkeypatch):
    router, queues = setup_router(monkeypatch, "remote", [80, 70, 49], {0: 55, 1: 25, 2: 101})
    request = queues[1][0]
    router.request_arrival = Mock()
    monkeypatch.setattr(batch_admission, "inter_region_delay", lambda: 0.4)
    router.batch_tick()
    assert not queues[1] and queues[0] and queues[2]
    assert router.releases == {(1, 2): 1}
    assert simulator.async_count == 1
    router.request_arrival.assert_not_called()
    delay, deliver = simulator.schedule_event.call_args_list[0].args
    assert delay == 0.4
    deliver()
    router.request_arrival.assert_called_once_with(request, region_id=2)


@pytest.mark.parametrize("guard", ["preferred", "capacity", "local_queue", "local_prod", "no_reroute", "observe"])
def test_no_release_to_ineligible_or_busy_target(monkeypatch, guard):
    router, queues = setup_router(monkeypatch, "observe" if guard == "observe" else "remote",
                                  [80, 50 if guard == "capacity" else 49], {0: 1})
    if guard == "preferred":
        queues[0][0].region_priority = [0]
    if guard == "local_queue":
        queues[1] = deque([SimpleNamespace(arrival_timestamp=100)])
    if guard == "local_prod":
        simulator.sim.batch_prod = {MODEL: {1: deque([SimpleNamespace(arrival_timestamp=100)])}}
    router.no_reroute = guard == "no_reroute"
    router.batch_tick()
    assert queues[0] and not router.releases and simulator.async_count == 0
    simulator.schedule_event.assert_called_once_with(1, router.batch_tick)


def test_capped_niw_duration_includes_missing_or_late_completions_and_cutoff_boundary():
    arrivals = pd.DataFrame({"request_id": [0, 1, 2, 3], "arrival_timestamp": [5, 10, 40, 99],
                             "model_type": [MODEL] * 4})
    completions = pd.Series([15, 100, 110], index=[0, 1, 2], name="completion_time")
    row = niw_elapsed(arrivals, completions, 100).loc[MODEL]
    assert row.niw_elapsed_mean_s == (10 + 90 + 60 + 1) / 4
    assert row.niw_pending_60s == 1


def test_paced_remote_releases_only_on_every_third_tick(monkeypatch):
    router, queues = setup_router(monkeypatch, "paced", [80, 20], {0: 1})
    router.batch_tick()
    assert queues[0] and not router.releases
    monkeypatch.setattr(simulator, "clock", lambda: 102)
    router.batch_tick()
    assert not queues[0] and router.releases == {(0, 1): 1}


@pytest.mark.parametrize("mode", ["paced", "universal"])
def test_multimodel_priority_and_shared_region_limits(monkeypatch, mode):
    router, bloom = setup_router(monkeypatch, mode, [80, 20, 20], {0: 20})
    other = "unlisted-model"
    for region in router.region_routers.values():
        region.model_endpoint_routers[other] = None
    # The other model is oldest at origin 0, and also waits at origin 1.
    # Both want region 2. Bloom could reach region 1 if origin 0 sent twice.
    requests = {origin: deque([SimpleNamespace(model_type=other, arrival_timestamp=arrival,
                                               region_priority=[2])]) for origin, arrival in [(0, 1), (1, 5)]}
    simulator.sim.opp[other] = requests
    router.region_clusters[1].get_memory.side_effect = lambda name: 80 if name == other else 20
    router.batch_tick()  # t=100, outside the three-second cadence
    assert not router.releases
    monkeypatch.setattr(simulator, "clock", lambda: 102)
    router.batch_tick()
    if mode == "universal":
        assert not requests[0] and requests[1] and bloom[0]
        assert router.releases == {(0, 2): 1}
        assert router.releases_by_model == {other: 1}
    else:
        assert requests[0] and requests[1] and not bloom[0]
        assert router.releases == {(0, 1): 1}
