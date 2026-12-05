from model_endpoint_router import RoundRobin


class QueueRouter(RoundRobin):
    """Send a request to a deployment with a lightly queued serving instance."""

    def dispatch(self, request):
        choices = []
        for app in self.applications:
            capacity = app.get_max_memory()
            if capacity > 0 and app.instances:
                pending = min(instance.sched_pending_tokens for instance in app.instances)
                choices.append((pending, app.get_memory() / capacity, app.application_id))
        if not choices:
            raise ValueError(f"No serving deployment for {self.model_name}")
        self.schedulers[min(choices)[2]].request_arrival(request)
