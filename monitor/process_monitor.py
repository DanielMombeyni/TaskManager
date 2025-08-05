import psutil
from typing import List, Dict, Any
import time
import logging


logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)


class ProcessMonitor:
    def __init__(self, max_processes: int = 25):
        self.max_processes = max_processes
        self.process_limits: Dict[int, Dict[str, float]] = {}

    def get_processes(self) -> List[Dict[str, Any]]:
        processes = []
        psutil.cpu_percent(interval=0.1)

        for proc in psutil.process_iter(
            [
                "pid",
                "name",
                "cpu_percent",
                "memory_percent",
                "memory_info",
                "status",
                "username",
            ]
        ):
            try:
                with proc.oneshot():
                    process_info = self._create_process_info(proc.info)
                    processes.append(process_info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        return processes

    def _create_process_info(self, proc_info: Dict) -> Dict[str, Any]:
        return {
            "pid": proc_info["pid"],
            "name": proc_info["name"],
            "cpu_pct": proc_info["cpu_percent"],
            "mem_pct": proc_info["memory_percent"],
            "mem_bytes": proc_info["memory_info"].rss,
            "status": proc_info["status"],
            "user": self._format_username(proc_info["username"]),
            "limits": self.process_limits.get(proc_info["pid"], {}),
        }

    @staticmethod
    def _format_username(username: str) -> str:
        if not username:
            return "SYSTEM"
        return username.split("\\")[-1]

    def sort_processes(
        self, processes: List[Dict], sort_column: str = "cpu", descending: bool = True
    ) -> List[Dict]:
        key_func = {
            "cpu": lambda x: x["cpu_pct"],
            "mem": lambda x: x["mem_pct"],
            "name": lambda x: x["name"].lower(),
            "pid": lambda x: x["pid"],
        }.get(sort_column, lambda x: x["cpu_pct"])

        return sorted(processes, key=key_func, reverse=descending)

    def set_process_limit(self, pid: int, limit_type: str, limit_value: float):
        if limit_type not in ["cpu", "mem", "gpu", "net"]:
            logging.error(
                f"Invalid limit type: {limit_type}. Must be one of: cpu, mem, gpu, net."
            )
            raise ValueError(f"Invalid limit type: {limit_type}")
        if not (0 <= limit_value <= 100):
            logging.error(
                f"Invalid limit value: {limit_value}. Must be between 0 and 100."
            )
            raise ValueError(f"Invalid limit value: {limit_value}")
        if pid not in self.process_limits:
            self.process_limits[pid] = {}
        self.process_limits[pid][limit_type] = limit_value
        logging.info(f"Set {limit_type} limit for PID {pid} to {limit_value}%")
        self._enforce_limit(pid, limit_type, limit_value)

    def remove_process_limit(self, pid: int, limit_type: str = None):
        """Remove a specific limit or all limits for a process."""
        if pid not in self.process_limits:
            logging.error(f"No limits set for PID {pid}")
            raise ValueError(f"No limits set for PID {pid}")

        if limit_type:
            if limit_type not in self.process_limits[pid]:
                logging.error(f"No {limit_type} limit set for PID {pid}")
                raise ValueError(f"No {limit_type} limit set for PID {pid}")
            del self.process_limits[pid][limit_type]
            logging.info(f"Removed {limit_type} limit for PID {pid}")
            if not self.process_limits[pid]:  # Remove PID entry if no limits remain
                del self.process_limits[pid]
        else:
            del self.process_limits[pid]
            logging.info(f"Removed all limits for PID {pid}")

        # Reset process priority/affinity if no limits remain
        if pid not in self.process_limits:
            try:
                proc = psutil.Process(pid)
                proc.nice(
                    psutil.NORMAL_PRIORITY_CLASS if psutil.WINDOWS else 0
                )  # Reset to normal priority
                proc.cpu_affinity([])  # Reset to all available CPUs
                logging.info(f"Reset priority and CPU affinity for PID {pid}")
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                logging.warning(
                    f"Cannot reset settings for PID {pid}: Process not found or access denied."
                )

    def enforce_limits(self):
        """Periodically check and enforce resource limits for all processes."""
        for pid, limits in self.process_limits.items():
            for limit_type, limit_value in limits.items():
                try:
                    self._enforce_limit(pid, limit_type, limit_value)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    logging.warning(f"Process {pid} no longer exists or access denied.")
                    continue

    def _enforce_limit(self, pid: int, limit_type: str, limit_value: float):
        """Enforce a single resource limit for a process."""
        try:
            proc = psutil.Process(pid)
            if limit_type == "cpu":
                current_cpu = proc.cpu_percent(interval=0.1)
                if current_cpu > limit_value:
                    proc.nice(
                        psutil.BELOW_NORMAL_PRIORITY_CLASS if psutil.WINDOWS else 10
                    )
                    logging.warning(
                        f"PID {pid} exceeded CPU limit ({current_cpu}% > {limit_value}%). Lowered priority."
                    )
                    if psutil.cpu_count() > 1:
                        proc.cpu_affinity([0])
                        logging.info(f"Restricted PID {pid} to single CPU core.")
            elif limit_type == "mem":
                current_mem = proc.memory_percent()
                if current_mem > limit_value:
                    logging.warning(
                        f"PID {pid} exceeded memory limit ({current_mem}% > {limit_value}%)."
                    )
                    # proc.terminate()  # Uncomment to terminate process
            # Placeholder for GPU and Network limits (not implemented)
            elif limit_type in ["gpu", "net"]:
                logging.info(
                    f"Limit type {limit_type} not enforced for PID {pid} (not implemented)."
                )
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            logging.warning(
                f"Cannot enforce limit for PID {pid}: Process not found or access denied."
            )
