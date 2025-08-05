import psutil
import math


class SystemMonitor:
    def __init__(self):
        self.cpu_count = psutil.cpu_count()
        self.total_mem = psutil.virtual_memory().total

    def get_cpu_stats(self):
        return {"percent": psutil.cpu_percent(interval=0.1), "cores": self.cpu_count}

    def get_memory_stats(self):
        mem = psutil.virtual_memory()
        return {"percent": mem.percent, "used": mem.used, "total": self.total_mem}

    def get_swap_stats(self):
        swap = psutil.swap_memory()
        return {"percent": swap.percent, "used": swap.used, "total": swap.total}

    @staticmethod
    def format_bytes(bytes):
        if bytes == 0:
            return "0B"
        units = ["B", "KB", "MB", "GB", "TB"]
        magnitude = int(math.floor(math.log(bytes, 1024)))
        return f"{bytes / (1024 ** magnitude):.1f}{units[magnitude]}"
