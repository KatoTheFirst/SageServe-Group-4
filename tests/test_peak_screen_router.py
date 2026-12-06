from types import SimpleNamespace
from unittest.mock import Mock

from experiments.peak_correction.queue_router import QueueRouter
from experiments.peak_correction.adaptive import AdaptivePressure
from experiments.peak_correction.bloom_capacity import BacklogCapacity, BacklogRetention, PendingCapacity
import simulator


def test_queue_router_picks_serving_deployment_with_shortest_instance_queue():
    router = QueueRouter.__new__(QueueRouter)
    router.applications = []
    router.schedulers = {}
    for i, (capacity, memory, queue) in enumerate([(0, 0, 0), (100, 10, 500), (100, 20, 40), (100, 40, 40)]):
        app = Mock(application_id=i, instances=[SimpleNamespace(sched_pending_tokens=queue)])
        app.get_max_memory.return_value = capacity
        app.get_memory.return_value = memory
        router.applications.append(app)
        router.schedulers[i] = Mock()
    request = object()
    router.dispatch(request)
    router.schedulers[2].request_arrival.assert_called_once_with(request)
    assert sum(s.request_arrival.call_count for s in router.schedulers.values()) == 1


def test_bloom_guard_only_relaxes_for_arrived_work_old_enough_in_its_region(monkeypatch):
    model = "bloom-176b"
    head = SimpleNamespace(arrival_timestamp=1001)
    queues = {model: {0: [SimpleNamespace(arrival_timestamp=0)], 1: [head]}}
    monkeypatch.setattr(simulator, "sim", SimpleNamespace(batch_prod={}, opp=queues))
    monkeypatch.setattr(simulator, "clock", lambda: 1000)
    scale = Mock(return_value=True)
    monkeypatch.setattr(AdaptivePressure, "_scale_up", scale)
    policy = BacklogCapacity.__new__(BacklogCapacity)
    policy.max_wait = 120
    policy.cluster = SimpleNamespace(region_id=1)
    policy.memory_utilization = Mock(return_value=0.65)
    endpoint = Mock(model_name=model)
    endpoint.instance_counts.return_value = (10, 1)
    assert not policy._scale_up(endpoint, "request")
    head.arrival_timestamp = 881
    assert not policy._scale_up(endpoint, "request")
    head.arrival_timestamp = 880
    assert policy._scale_up(endpoint, "request")
    scale.assert_called_once_with(endpoint, "request")


def test_pending_guard_allows_first_machine_and_high_pressure(monkeypatch):
    scale = Mock(return_value=True)
    monkeypatch.setattr(AdaptivePressure, "_scale_up", scale)
    policy = PendingCapacity.__new__(PendingCapacity)
    policy.memory_utilization = Mock(return_value=0.7)
    endpoint = Mock(model_name="bloom-176b")
    endpoint.instance_counts.return_value = (5, 0)
    assert policy._scale_up(endpoint, "request")
    endpoint.instance_counts.return_value = (5, 1)
    assert not policy._scale_up(endpoint, "request")
    policy.memory_utilization.return_value = 0.85
    assert policy._scale_up(endpoint, "request")


def test_retention_delays_bloom_downscale_only_when_local_batch_has_waited(monkeypatch):
    head = SimpleNamespace(arrival_timestamp=941)
    queues = {"bloom-176b": {1: [head]}}
    monkeypatch.setattr(simulator, "sim", SimpleNamespace(batch_prod={}, opp=queues))
    monkeypatch.setattr(simulator, "clock", lambda: 1000)
    scale = Mock(return_value=True)
    monkeypatch.setattr(AdaptivePressure, "_scale_down", scale)
    policy = BacklogRetention.__new__(BacklogRetention)
    policy.cluster = SimpleNamespace(region_id=1)
    endpoint = Mock(model_name="bloom-176b")
    assert policy._scale_down(endpoint, "request")
    head.arrival_timestamp = 940
    assert not policy._scale_down(endpoint, "request")
    endpoint.model_name = "llama2-70b"
    assert policy._scale_down(endpoint, "request")
