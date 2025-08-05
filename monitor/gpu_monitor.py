try:
    import GPUtil
except ImportError:
    GPUtil = None


class GPUMonitor:
    def __init__(self):
        self.has_gpu = GPUtil is not None

    def get_gpu_stats(self):
        if not self.has_gpu:
            return []

        try:
            gpus = GPUtil.getGPUs()
            return [
                {
                    "id": gpu.id,
                    "name": gpu.name,
                    "load": gpu.load * 100,
                    "memory_used": gpu.memoryUsed,
                    "memory_total": gpu.memoryTotal,
                    "temperature": gpu.temperature,
                }
                for gpu in gpus
            ]
        except Exception:
            return []
