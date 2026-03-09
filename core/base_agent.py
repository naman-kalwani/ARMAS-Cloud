"""
Base Agent Class - Perceive → Decide → Act loop
All agents inherit from this abstract class
"""
import threading
import time
from abc import ABC, abstractmethod
from core.event_store import EventStore, Event


class BaseAgent(ABC):
    def __init__(self, name: str, interval: float = 2.0):
        self.name = name
        self.interval = interval
        self.store = EventStore()
        self.running = False
        self._thread = None
        self.status = "idle"

    def start(self):
        self.running = True
        self.status = "running"
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self.running = False
        self.status = "stopped"

    def _loop(self):
        while self.running:
            try:
                context = self.perceive()
                decision = self.decide(context)
                self.act(decision, context)
            except Exception as e:
                self.store.add_alert("error", f"{self.name} error: {str(e)}", self.name)
            time.sleep(self.interval)

    def publish(self, event_type: str, data: dict, priority: int = 1):
        event = Event(self.name, event_type, data, priority)
        self.store.publish(event)

    @abstractmethod
    def perceive(self) -> dict:
        """Collect observations from environment"""
        pass

    @abstractmethod
    def decide(self, context: dict) -> dict:
        """Analyze context and make decision"""
        pass

    @abstractmethod
    def act(self, decision: dict, context: dict):
        """Execute decision and publish events"""
        pass
