import psutil
import time


class NetworkMonitor:
    def __init__(self):
        self.prev_net_io = psutil.net_io_counters()
        self.prev_net_time = time.time()

    def get_network_stats(self):
        current_net_io = psutil.net_io_counters()
        current_time = time.time()
        time_diff = current_time - self.prev_net_time

        sent_speed = (
            current_net_io.bytes_sent - self.prev_net_io.bytes_sent
        ) / time_diff
        recv_speed = (
            current_net_io.bytes_recv - self.prev_net_io.bytes_recv
        ) / time_diff

        self.prev_net_io = current_net_io
        self.prev_net_time = current_time

        return {
            "sent_speed": sent_speed,
            "recv_speed": recv_speed,
            "sent_total": current_net_io.bytes_sent,
            "recv_total": current_net_io.bytes_recv,
        }
