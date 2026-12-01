import logging

from abc import ABC, abstractmethod
from collections import deque
import random

from request import Request
from simulator import clock, schedule_event, cancel_event, reschedule_event

from time import time

LTUA_WINDOW = 20 * 60   # = arbiter.LTUA_WINDOW (D45 E; không import arbiter để tránh vòng import)

MIN_DEPLOYMENT_INSTANCES = 2
MAX_DEPLOYMENT_INSTANCES = 3

class ModelEndpointRouter(ABC):
    """
    Router routes Requests to Application Schedulers.
    """
    def __init__(self,
                 region,
                 model_name,
                 start_state,
                 scaling_interval,
                 scaling_level,
                 short_term_scaling,
                 overheads,
                 min_instances=MIN_DEPLOYMENT_INSTANCES,
                 max_instances=None):
        self.region = region
        self.model_name = model_name
        self.overheads = overheads
        self.start_state = start_state
        self.applications = []
        self.schedulers = {}

        # request queues
        # self.pending_queue = []
        # self.executing_queue = []
        # self.completed_queue = []
        self.pending_requests = 0
        self.pending_tokens = 0

        self.scaling_interval = scaling_interval
        self.scaling_level = scaling_level
        self.last_scale_timestamp = -1e9

        self.short_term_scaling = short_term_scaling
        if min_instances < MIN_DEPLOYMENT_INSTANCES or (max_instances is not None and max_instances < min_instances):
            raise ValueError(f"Invalid instance limits for {model_name}")
        self.min_instances = min_instances
        self.max_instances = max_instances

    def add_application(self, application):
        self.applications.append(application)
        self.schedulers[application.application_id] = application.scheduler

    def remove_application(self, application):
        self.applications.remove(application)
        self.schedulers.pop(application.application_id)

    def run(self):
        pass

    @property
    def total_instances(self):
        if len(self.schedulers.values()) == 0:
            return 0
        return sum([scheduler.instance_count for scheduler in self.schedulers.values()])

    @abstractmethod
    def route(self, *args):
        """
        Main routing logic
        """
        raise NotImplementedError

    def request_arrival(self, request:Request):
        request.arrive_at_model_endpoint_router()
        # self.pending_queue.append(request)
        self.pending_requests += 1
        self.pending_tokens += request.token_size
        self.route_request(request)

    def request_completion(self, request:Request):
        request.complete_at_model_endpoint_router()
        # self.executing_queue.remove(request)
        self.pending_requests -= 1
        self.pending_tokens -= request.token_size
        # self.completed_queue.append(request)
        self.region.region_router.request_completion(request)

    def route_request(self, request):
        self.route(request)
        # self.pending_queue.remove(request)
        # self.executing_queue.append(request)

    def get_memory(self):
        memory = 0
        for application in self.applications:
            memory += application.get_memory()
        return memory

    def instance_count(self):
        """Số instance của endpoint, kể cả đang lấy lại spot / khởi động (như arbiter.size)."""
        return sum(self.instance_counts())

    def instance_counts(self):
        """Return the ready and pending instance counts."""
        return (
            sum(len(app.instances) for app in self.applications),
            sum(app.pending_instances for app in self.applications),
        )

    def get_max_memory(self):
        """
        Get model endpoint max memory available.
        """
        max_memory = 0
        for application in self.applications:
            max_memory += application.get_max_memory()
        return max_memory
    
    def get_max_instance_util(self):
        return max([app.get_max_instance_util() for app in self.applications])

    def save_results(self):
        pass

    def __str__(self):
        return f"ModelEndpointRouter {self.model_name} - {self.region.region_name}"


class RoundRobin(ModelEndpointRouter):
    """
    NOTE: This is JSQ
    TODO: Rename
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.idx = -1
        self.current_request = None
        self.recent_tokens = deque()     # (thời điểm, prompt_size) của IW có vùng gốc ở đây, 60 s gần nhất – cùng đại lượng với dự báo ARIMA mà LT-UA so (§6.4)
        self.recent_token_sum = 0
        self.iw_window_start, self.iw_window_count, self.iw_window_sum = None, 0, 0   # D45 E: cộng dồn từ đầu cửa sổ LT-UA
        self.iw_total_count, self.iw_total_sum = 0, 0                               # D45 E: trung bình prompt IW đã quan sát

    def record_iw_tokens(self, tokens):
        now = clock()
        self.recent_tokens.append((now, tokens))
        self.recent_token_sum += tokens
        self.iw_total_count += 1
        self.iw_total_sum += tokens
        start = 3600 * (now // 3600) + 3600 - LTUA_WINDOW
        if now >= start:
            if self.iw_window_start != start:
                self.iw_window_start, self.iw_window_count, self.iw_window_sum = start, 0, 0
            self.iw_window_count += 1
            self.iw_window_sum += tokens

    def iw_tokens_since(self, start):
        """(số request, Σ prompt) IW có vùng gốc ở đây đến trong [start, bây giờ] của cửa sổ LT-UA hiện tại."""
        if self.iw_window_start != start:
            return 0, 0
        return self.iw_window_count, self.iw_window_sum

    def iw_mean_prompt(self):
        return self.iw_total_sum / self.iw_total_count if self.iw_total_count else None

    def tokens_last_minute(self):
        while self.recent_tokens and self.recent_tokens[0][0] < clock() - 60:
            self.recent_token_sum -= self.recent_tokens.popleft()[1]
        return self.recent_token_sum
    """
    Forwards request to the appropriate scheduler without any overheads.
    """
    def route(self, request):
        if self.short_term_scaling and clock() > self.last_scale_timestamp + self.scaling_interval:
            self.current_request = request
            # §7.1 "cooldown period of 15s between scaling events" (D30, theo patch T24 của Đoàn Việt Đức; áp cho mọi chiến lược):
            # scaling event = lần gọi scale() làm số instance của endpoint đổi (tính cả pending). Mốc 15 s tính từ lúc quyết định;
            # lần gọi không co giãn hoặc bị chặn không đặt lại mốc.
            before = self.instance_count()
            self.region.region_cluster.arbiter.scale(self)
            if self.instance_count() != before:
                self.last_scale_timestamp = clock()

        schedule_event(self.overheads.routing_delay, lambda: self.dispatch(request))

    def dispatch(self, request):
        # bài báo §6.1: deployment có bộ nhớ hiệu dụng thấp nhất; scheduler chọn instance ít token chờ nhất
        # deployment chỉ có instance đang lấy lại / khởi động (chưa phục vụ) thì chưa nhận request
        utilizations = {}
        for app in self.applications:
            capacity = app.get_max_memory()
            if capacity > 0:
                utilizations[app.application_id] = app.get_memory() / capacity
        if not utilizations:
            raise ValueError(f"No serving deployment for {self.model_name}")
        scheduler = self.schedulers[min(utilizations, key=utilizations.get)]
        scheduler.request_arrival(request)

class ChironRoundRobin(RoundRobin):
    """
    Chiron model endpoint router.
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.prompt_time = 10
        self.decode_throughput = 100
    def set_prompt_time(self, prompt_time):
        """
        Set the prompt time for the model endpoint router.
        """
        self.prompt_time = prompt_time
    def set_decode_throughput(self, decode_throughput):
        """
        Set the decode throughput for the model endpoint router.
        """
        self.decode_throughput = decode_throughput
