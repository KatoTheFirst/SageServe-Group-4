"""Opt-in LT-UA controllers for the 24-hour comparison."""
from arbiter import GlobalArbiterARIMAChecking
from global_arbiter import MilpGlobalArbiter
from simulator import clock


MODELS = ("bloom-176b", "llama2-70b")


class AdaptiveForecast(MilpGlobalArbiter):
    def _ilp_peak(self, start_minute, model, region, raw_peak, niw_buffer):
        super()._ilp_peak(start_minute, model, region, raw_peak, niw_buffer)
        target = raw_peak
        if start_minute >= 60 and model in MODELS:
            regions = self.region_routers if region is None else (region,)
            observed = [self.observed.get((r, model), {}) for r in regions]
            means = [sum(s.get(m, 0) for s in observed for m in range(begin, begin + 10)) / 10
                     for begin in range(start_minute - 30, start_minute, 10)]
            older, previous, recent = means
            if recent > previous > older:
                target = max(raw_peak, recent + min(recent - previous, previous - older))
            else:
                target = min(raw_peak, 1.1 * max(means))
        self.ilp_peak_log[-1].update(correction="adaptive", margin_tpm=target - raw_peak,
                                     corrected_iw_peak_tpm=target, ilp_demand_tpm=target + niw_buffer)
        return target + niw_buffer


class AdaptivePressure(GlobalArbiterARIMAChecking):
    def __init__(self, cluster, overheads):
        super().__init__(cluster, overheads)
        self.low_since = {}

    def scale(self, model_endpoint):
        name = model_endpoint.model_name
        if name in MODELS:
            utilization = self.memory_utilization(model_endpoint)
            ready, pending = model_endpoint.instance_counts()
            spare = (not pending and ready > model_endpoint.min_instances and utilization is not None
                     and utilization * ready / (ready - 1) < 0.55)
            now = clock()
            if not spare:
                self.low_since.pop(name, None)
            elif name not in self.low_since:
                self.low_since[name] = now
            if self._can_scale(model_endpoint) and not pending:
                delta = self.changes.get(name, 0)
                if utilization is not None and utilization > 0.8 and delta <= 0:
                    if self._scale_up(model_endpoint, "request"):
                        self.log_state(model_endpoint, utilization)
                        return
                if spare and delta >= 0 and now - self.low_since[name] >= 600:
                    if self._scale_down(model_endpoint, "request"):
                        self.low_since[name] = now
                        self.log_state(model_endpoint, utilization)
                        return
        super().scale(model_endpoint)
