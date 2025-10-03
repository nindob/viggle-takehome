"""
Performance monitoring and optimization utilities.
"""

import asyncio
import logging
import time
from functools import wraps
from typing import Dict, List, Any, Callable
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class PerformanceMonitor:
    """Monitor and track performance metrics across the application."""

    def __init__(self):
        """Initialize the performance monitor."""
        self.metrics: Dict[str, List[float]] = {}
        self.slow_operations: List[Dict] = []
        self.error_counts: Dict[str, int] = {}

    def track_operation(self, operation_name: str, duration: float, metadata: Dict = None):
        """Track the performance of an operation."""
        if operation_name not in self.metrics:
            self.metrics[operation_name] = []

        self.metrics[operation_name].append(duration)

        # Track slow operations (>5 seconds)
        if duration > 5.0:
            self.slow_operations.append({
                "operation": operation_name,
                "duration": duration,
                "timestamp": datetime.now(),
                "metadata": metadata or {}
            })

    def track_error(self, operation_name: str):
        """Track errors for an operation."""
        if operation_name not in self.error_counts:
            self.error_counts[operation_name] = 0
        self.error_counts[operation_name] += 1

    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get a summary of all performance metrics."""
        summary = {}

        for operation, durations in self.metrics.items():
            if durations:
                summary[operation] = {
                    "count": len(durations),
                    "avg_duration": sum(durations) / len(durations),
                    "min_duration": min(durations),
                    "max_duration": max(durations),
                    "total_duration": sum(durations),
                    "error_count": self.error_counts.get(operation, 0),
                    "error_rate": self.error_counts.get(operation, 0) / len(durations)
                }

        return summary

    def get_slow_operations(self, limit: int = 10) -> List[Dict]:
        """Get the slowest operations."""
        return sorted(
            self.slow_operations,
            key=lambda x: x["duration"],
            reverse=True
        )[:limit]

    def cleanup_old_metrics(self, max_age_hours: int = 1):
        """Clean up old metrics to prevent memory bloat."""
        # Keep only recent slow operations
        cutoff = datetime.now() - timedelta(hours=max_age_hours)
        self.slow_operations = [
            op for op in self.slow_operations
            if op["timestamp"] > cutoff
        ]

        # Reset metrics periodically to prevent unbounded growth
        if any(len(durations) > 1000 for durations in self.metrics.values()):
            for operation in self.metrics:
                # Keep only the last 500 measurements
                self.metrics[operation] = self.metrics[operation][-500:]


def performance_monitor(operation_name: str = None):
    """Decorator to automatically monitor function performance."""
    def decorator(func: Callable):
        name = operation_name or f"{func.__module__}.{func.__name__}"

        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                duration = time.time() - start_time
                perf_monitor.track_operation(name, duration)
                return result
            except Exception as e:
                duration = time.time() - start_time
                perf_monitor.track_operation(name, duration)
                perf_monitor.track_error(name)
                raise

        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                duration = time.time() - start_time
                perf_monitor.track_operation(name, duration)
                return result
            except Exception as e:
                duration = time.time() - start_time
                perf_monitor.track_operation(name, duration)
                perf_monitor.track_error(name)
                raise

        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper

    return decorator


class CacheManager:
    """Simple in-memory cache for frequently accessed data."""

    def __init__(self, default_ttl: int = 300):  # 5 minutes default
        """Initialize the cache manager."""
        self.cache: Dict[str, Dict] = {}
        self.default_ttl = default_ttl

    def get(self, key: str) -> Any:
        """Get a value from cache."""
        if key not in self.cache:
            return None

        entry = self.cache[key]
        if datetime.now() > entry["expires"]:
            del self.cache[key]
            return None

        return entry["value"]

    def set(self, key: str, value: Any, ttl: int = None) -> None:
        """Set a value in cache."""
        ttl = ttl or self.default_ttl
        self.cache[key] = {
            "value": value,
            "expires": datetime.now() + timedelta(seconds=ttl),
            "created": datetime.now()
        }

    def delete(self, key: str) -> bool:
        """Delete a value from cache."""
        if key in self.cache:
            del self.cache[key]
            return True
        return False

    def cleanup(self):
        """Remove expired entries from cache."""
        now = datetime.now()
        expired_keys = [
            key for key, entry in self.cache.items()
            if now > entry["expires"]
        ]

        for key in expired_keys:
            del self.cache[key]

        if expired_keys:
            logger.info(f"Cleaned up {len(expired_keys)} expired cache entries")

    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        return {
            "total_entries": len(self.cache),
            "memory_usage_mb": sum(
                len(str(entry["value"])) for entry in self.cache.values()
            ) / (1024 * 1024)
        }


# Global instances
perf_monitor = PerformanceMonitor()
cache_manager = CacheManager()


# Background task to cleanup metrics and cache
async def cleanup_task():
    """Background task to clean up performance data and cache."""
    while True:
        try:
            await asyncio.sleep(300)  # Run every 5 minutes
            perf_monitor.cleanup_old_metrics()
            cache_manager.cleanup()
        except Exception as e:
            logger.error(f"Error in cleanup task: {e}")