from arbiter import GlobalArbiterARIMAChecking


class BloomCapacity(GlobalArbiterARIMAChecking):
    """Require higher memory pressure before adding another Bloom VM on a request."""
    def _scale_up(self, model_endpoint, trigger):
        if model_endpoint.model_name == "bloom-176b" and trigger == "request":
            usage = self.memory_utilization(model_endpoint)
            _, pending = model_endpoint.instance_counts()
            if pending or usage is None or usage < 0.78:
                return False
        return super()._scale_up(model_endpoint, trigger)
