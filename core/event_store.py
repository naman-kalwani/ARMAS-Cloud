"""
Event Store - Shared Blackboard for Agent Communication
Acts as the central nervous system of the multi-agent framework
"""
import threading
import time
from collections import deque
from datetime import datetime
from typing import Dict, List, Any, Optional

class Event:
    def __init__(self, source: str, event_type: str, data: Dict[str, Any], priority: int = 1):
        self.id = f"{source}_{int(time.time()*1000)}"
        self.source = source
        self.event_type = event_type
        self.data = data
        self.priority = priority
        self.timestamp = datetime.now()

    def to_dict(self):
        return {
            "id": self.id,
            "source": self.source,
            "event_type": self.event_type,
            "data": self.data,
            "priority": self.priority,
            "timestamp": self.timestamp.strftime("%H:%M:%S")
        }


class EventStore:
    """
    Singleton shared event store (blackboard model).
    Agents publish and consume events asynchronously.
    """
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.events: deque = deque(maxlen=500)
        self.agent_proposals: Dict[str, Dict] = {}
        self.system_metrics_history: deque = deque(maxlen=200)
        self.decisions_history: deque = deque(maxlen=100)
        self.alerts: deque = deque(maxlen=50)
        self._lock = threading.Lock()

    def publish(self, event: Event):
        with self._lock:
            self.events.append(event.to_dict())

    def publish_metrics(self, metrics: Dict):
        with self._lock:
            metrics["timestamp"] = datetime.now().strftime("%H:%M:%S")
            self.system_metrics_history.append(metrics)

    def propose_action(self, agent_name: str, action: str, utility: float, details: Dict):
        with self._lock:
            self.agent_proposals[agent_name] = {
                "agent": agent_name,
                "action": action,
                "utility": utility,
                "details": details,
                "timestamp": datetime.now().strftime("%H:%M:%S")
            }

    def record_decision(self, decision: Dict):
        with self._lock:
            decision["timestamp"] = datetime.now().strftime("%H:%M:%S")
            self.decisions_history.append(decision)

    def add_alert(self, level: str, message: str, source: str):
        with self._lock:
            self.alerts.append({
                "level": level,
                "message": message,
                "source": source,
                "timestamp": datetime.now().strftime("%H:%M:%S")
            })

    def get_latest_metrics(self) -> Optional[Dict]:
        with self._lock:
            if self.system_metrics_history:
                return self.system_metrics_history[-1]
            return None

    def get_metrics_history(self, n: int = 60) -> List[Dict]:
        with self._lock:
            return list(self.system_metrics_history)[-n:]

    def get_recent_events(self, n: int = 20) -> List[Dict]:
        with self._lock:
            return list(self.events)[-n:]

    def get_recent_decisions(self, n: int = 10) -> List[Dict]:
        with self._lock:
            return list(self.decisions_history)[-n:]

    def get_proposals(self) -> Dict:
        with self._lock:
            return dict(self.agent_proposals)

    def get_alerts(self, n: int = 10) -> List[Dict]:
        with self._lock:
            return list(self.alerts)[-n:]

    def clear_proposals(self):
        with self._lock:
            self.agent_proposals.clear()

    def clear(self):
        """Clear all stored events, metrics, decisions, proposals, and alerts."""
        with self._lock:
            self.events.clear()
            self.agent_proposals.clear()
            self.system_metrics_history.clear()
            self.decisions_history.clear()
            self.alerts.clear()
