from types import SimpleNamespace
from unittest.mock import Mock

from experiments.peak_correction.queue_router import QueueRouter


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
