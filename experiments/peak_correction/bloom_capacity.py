from arbiter import GlobalArbiterARIMAChecking
from experiments.peak_correction.adaptive import AdaptivePressure
import simulator


def batch_is_waiting(model, region, max_wait):
    cutoff = simulator.clock() - max_wait
    queues = (source.get(model, {}).get(region)
              for source in (simulator.sim.batch_prod, simulator.sim.opp))
    return any(queue and queue[0].arrival_timestamp <= cutoff for queue in queues)


class BloomCapacity(GlobalArbiterARIMAChecking):
    """Require higher memory pressure before adding another Bloom VM on a request."""
    def _scale_up(self, model_endpoint, trigger):
        if model_endpoint.model_name == "bloom-176b" and trigger == "request":
            usage = self.memory_utilization(model_endpoint)
            _, pending = model_endpoint.instance_counts()
            if pending or usage is None or usage < 0.78:
                return False
        return super()._scale_up(model_endpoint, trigger)


class BacklogCapacity(AdaptivePressure):
    """Relax the Bloom scale-up guard when already-arrived batch work is waiting."""
    def __init__(self, cluster, overheads, max_wait=120):
        super().__init__(cluster, overheads)
        self.max_wait = max_wait

    def _scale_up(self, model_endpoint, trigger):
        name = model_endpoint.model_name
        if name == "bloom-176b" and trigger == "request":
            if not batch_is_waiting(name, self.cluster.region_id, self.max_wait):
                usage = self.memory_utilization(model_endpoint)
                _, pending = model_endpoint.instance_counts()
                if pending or usage is None or usage < 0.78:
                    return False
        return super()._scale_up(model_endpoint, trigger)


class BacklogRetention(AdaptivePressure):
    """Keep existing Bloom capacity when batch work has waited for a minute."""
    def _scale_down(self, model_endpoint, trigger):
        name = model_endpoint.model_name
        if name == "bloom-176b" and batch_is_waiting(name, self.cluster.region_id, 60):
            return False
        return super()._scale_down(model_endpoint, trigger)


class BacklogScaleUp(AdaptivePressure):
    """Let Bloom add one machine for sustained batch backlog with high memory use."""
    def __init__(self, cluster, overheads):
        super().__init__(cluster, overheads)
        self.last_batch_scale = -600

    def scale(self, model_endpoint):
        name = model_endpoint.model_name
        now = simulator.clock()
        if (name == "bloom-176b" and now - self.last_batch_scale >= 600
                and self._can_scale(model_endpoint) and not model_endpoint.instance_counts()[1]
                and batch_is_waiting(name, self.cluster.region_id, 300)):
            usage = self.memory_utilization(model_endpoint)
            if usage is not None and usage >= 0.55 and self._scale_up(model_endpoint, "request"):
                self.last_batch_scale = now
                if self.changes.get(name, 0) > 0:
                    self.changes[name] -= 1
                self.log_state(model_endpoint, usage)
                return
        super().scale(model_endpoint)


class PendingCapacity(AdaptivePressure):
    """Coalesce overlapping Bloom scale-outs unless ready machines are under high pressure."""
    def _scale_up(self, model_endpoint, trigger):
        if model_endpoint.model_name == "bloom-176b" and trigger == "request":
            _, pending = model_endpoint.instance_counts()
            if pending:
                usage = self.memory_utilization(model_endpoint)
                if usage is not None and usage < 0.85:
                    return False
        return super()._scale_up(model_endpoint, trigger)
