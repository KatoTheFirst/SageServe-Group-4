"""Optional, rate-limited service for already-arrived Bloom batch traffic."""
from collections import Counter
import logging

import simulator
from global_router import ProbabilisticRouter, inter_region_delay


class BatchAdmissionRouter(ProbabilisticRouter):
    def __init__(self, *args, admission_mode, **kwargs):
        super().__init__(*args, **kwargs)
        if admission_mode not in ("local", "remote", "paced", "observe"):
            raise ValueError("Unknown batch admission mode")
        self.admission_mode = admission_mode
        self.releases = Counter()

    def run(self):
        if simulator.clock() == 0:
            simulator.schedule_event(1, self.batch_tick)
        super().run()

    def batch_tick(self):
        now = simulator.clock()
        if self.admission_mode != "observe" and (self.admission_mode != "paced" or now % 3 == 0):
            self.release_waiting(now)
        if now % 3600 == 0:
            logging.info("Batch admission cumulative releases %s", dict(self.releases))
        simulator.schedule_event(1, self.batch_tick)

    def release_waiting(self, now):
        name = "bloom-176b"
        sim = simulator.sim
        usage = {}
        for region, cluster in self.region_clusters.items():
            if name not in self.region_routers[region].model_endpoint_routers:
                continue
            capacity = cluster.get_max_memory(name)
            if capacity > 0:
                usage[region] = cluster.get_memory(name) / capacity
        # Only queue heads whose requests have already waited 30 seconds are eligible.
        busy = [(q[0].arrival_timestamp, region) for region, q in sim.opp.get(name, {}).items()
                if q and q[0].arrival_timestamp <= now - 30 and usage.get(region, 0) >= 0.60]
        used = set()
        for _, origin in sorted(busy):
            if self.admission_mode == "local":
                if usage[origin] < 0.67:
                    simulator.feed_async_helper(sim.regions[origin], name)
                    self.releases[origin, origin] += 1
                continue
            if self.no_reroute:
                continue
            queue = sim.opp[name][origin]
            request = queue[0]
            for target in self._candidate_regions(request):
                if target in used or target == origin or usage.get(target, 1) >= 0.50:
                    continue
                # Give the receiving region's own ready batch requests priority.
                local = [source.get(name, {}).get(target) for source in (sim.opp, sim.batch_prod)]
                if any(q and q[0].arrival_timestamp <= now for q in local):
                    continue
                queue.popleft()
                simulator.async_count += 1
                simulator.schedule_event(inter_region_delay(),
                                         lambda r=request, t=target: self.request_arrival(r, region_id=t))
                used.add(target)
                self.releases[origin, target] += 1
                break
