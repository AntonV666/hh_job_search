import time
from collections import defaultdict

# Очень простая защита от флуда: N сообщений в окно T секунд
class RateLimiter:
    def __init__(self, max_msgs=8, window_sec=15):
        self.max_msgs = max_msgs
        self.window = window_sec
        self.store = defaultdict(list)

    def allow(self, user_id: int) -> bool:
        now = time.time()
        buf = self.store[user_id]
        # чистим старые события
        self.store[user_id] = [t for t in buf if now - t < self.window]
        if len(self.store[user_id]) >= self.max_msgs:
            return False
        self.store[user_id].append(now)
        return True

rate_limiter = RateLimiter()
