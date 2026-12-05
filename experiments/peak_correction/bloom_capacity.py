from arbiter import GlobalArbiterARIMAChecking
from experiments.peak_correction.adaptive import AdaptivePressure
import simulator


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
            cutoff = simulator.clock() - self.max_wait
            queues = (source.get(name, {}).get(self.cluster.region_id)
                      for source in (simulator.sim.batch_prod, simulator.sim.opp))
            overdue = any(q and q[0].arrival_timestamp <= cutoff for q in queues)
            if not overdue:
                usage = self.memory_utilization(model_endpoint)
                _, pending = model_endpoint.instance_counts()
                if pending or usage is None or usage < 0.78:
                    return False
        return super()._scale_up(model_endpoint, trigger)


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
