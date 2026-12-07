"""Optional, rate-limited service for already-arrived batch traffic."""
from collections import Counter
import logging

import simulator
from global_router import ProbabilisticRouter, inter_region_delay


class BatchAdmissionRouter(ProbabilisticRouter):
    def __init__(self, *args, admission_mode, **kwargs):
        super().__init__(*args, **kwargs)
        if admission_mode not in ("local", "remote", "paced", "universal", "observe", "admit_paced_hybrid"):
            raise ValueError("Unknown batch admission mode")
        self.admission_mode = admission_mode
        self.releases = Counter()
        self.releases_by_model = Counter()

    def run(self):
        if simulator.clock() == 0:
            simulator.schedule_event(1, self.batch_tick)
        super().run()

    def batch_tick(self):
        now = simulator.clock()
        paced = self.admission_mode in ("paced", "universal", "admit_paced_hybrid")
        if self.admission_mode != "observe" and (not paced or now % 3 == 0):
            self.release_waiting(now)
        if self.admission_mode == "admit_paced_hybrid":
            self.release_local_llama(now)
        if now % 3600 == 0:
            logging.info("Batch admission cumulative releases %s", dict(self.releases))
            if self.admission_mode == "universal":
                logging.info("Batch releases by model %s", dict(self.releases_by_model))
        simulator.schedule_event(1, self.batch_tick)

    def release_local_llama(self, now):
        """Use modest local headroom when a small Llama-2 endpoint has an aged queue."""
        name = "llama2-70b"
        sim = simulator.sim
        for region, queue in sim.opp.get(name, {}).items():
            if not queue or queue[0].arrival_timestamp > now - 45:
                continue
            endpoint = self.region_routers[region].model_endpoint_routers.get(name)
            if endpoint is None:
                continue
            ready, _ = endpoint.instance_counts()
            cluster = self.region_clusters[region]
            capacity = cluster.get_max_memory(name)
            if 0 < ready <= 4 and capacity > 0 and 0.60 <= cluster.get_memory(name) / capacity < 0.75:
                simulator.feed_async_helper(sim.regions[region], name)
                self.releases_by_model[name] += 1

    def memory_usage(self, name):
        usage = {}
        for region, cluster in self.region_clusters.items():
            if name not in self.region_routers[region].model_endpoint_routers:
                continue
            capacity = cluster.get_max_memory(name)
            if capacity > 0:
                usage[region] = cluster.get_memory(name) / capacity
        return usage

    def release_waiting(self, now):
        sim = simulator.sim
        busy = []
        usage_by_model = {}
        for name, queues in sim.opp.items():
            if self.admission_mode != "universal" and name != "bloom-176b":
                continue
            usage = self.memory_usage(name)
            usage_by_model[name] = usage
            busy.extend((q[0].arrival_timestamp, region, name) for region, q in queues.items()
                        if q and q[0].arrival_timestamp <= now - 30 and usage.get(region, 0) >= 0.60)
        sent = set()
        received = set()
        for _, origin, name in sorted(busy):
            if origin in sent:
                continue
            usage = usage_by_model[name]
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
                if target in received or target == origin or usage.get(target, 1) >= 0.50:
                    continue
                # Give the receiving region's own ready batch requests priority.
                local = [source.get(name, {}).get(target) for source in (sim.opp, sim.batch_prod)]
                if any(q and q[0].arrival_timestamp <= now for q in local):
                    continue
                queue.popleft()
                simulator.async_count += 1
                simulator.schedule_event(inter_region_delay(),
                                         lambda r=request, t=target: self.request_arrival(r, region_id=t))
                sent.add(origin)
                received.add(target)
                self.releases_by_model[name] += 1
                self.releases[origin, target] += 1
                break
