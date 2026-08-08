import platform
import time

import psutil

# Record startup time
START_TIME = time.time()


class SystemService:

    @classmethod
    def get_uptime(cls) -> float:
        """Get application uptime in seconds."""
        return time.time() - cls.get_startup_time()

    @staticmethod
    def get_startup_time() -> float:
        """Return the global start time."""
        return START_TIME

    @classmethod
    def get_system_stats(cls) -> dict:
        """Get CPU, Memory and OS statistics."""
        try:
            # interval=None does not block
            cpu_usage = psutil.cpu_percent(interval=None)
            mem = psutil.virtual_memory()
            mem_usage = mem.percent
        except Exception:
            cpu_usage = 0.0
            mem_usage = 0.0

        return {
            "os": platform.system(),
            "os_release": platform.release(),
            "cpu_usage_percent": cpu_usage,
            "memory_usage_percent": mem_usage,
            "uptime_seconds": cls.get_uptime(),
        }
