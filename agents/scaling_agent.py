"""
Scaling Agent
Proposes horizontal scaling actions based on CPU/response thresholds.
"""
import time
from core.base_agent import BaseAgent


class ScalingAgent(BaseAgent):
    """
    Proposes horizontal scaling actions based on CPU/response thresholds.
    """
    def __init__(self, simulator):
        super().__init__("ScalingAgent", interval=4.0)
        self.simulator = simulator
        self.last_scale_time = 0
        self.cooldown = 12  # seconds between scaling actions

    def perceive(self) -> dict:
        return self.store.get_latest_metrics() or {}

    def decide(self, context: dict) -> dict:
        if not context:
            return {"action": "none", "utility": 0.0, "reason": "No metrics"}

        cpu = context.get("cpu", 0)
        response = context.get("response_time", 0)
        instances = context.get("instance_count", 1)
        cooldown_ok = (time.time() - self.last_scale_time) > self.cooldown

        if not cooldown_ok:
            return {"action": "none", "utility": 0.0, "reason": "Cooldown active"}

        # Scale UP conditions
        if cpu > 78 or response > 600:
            perf_score = min(1.0, (cpu - 78) / 22) if cpu > 78 else min(1.0, (response - 600) / 400)
            utility = round(0.7 * perf_score + 0.3 * (1 - instances / 8), 3)
            return {
                "action": "scale_up",
                "utility": utility,
                "reason": f"CPU={cpu}% Response={response}ms",
                "count": 1
            }

        # Scale DOWN conditions
        if cpu < 25 and instances > 1:
            utility = round(0.6 * (25 - cpu) / 25 + 0.4 * (instances / 8), 3)
            return {
                "action": "scale_down",
                "utility": utility,
                "reason": f"Low CPU={cpu}%, {instances} instances running",
                "count": 1
            }

        return {"action": "none", "utility": 0.0, "reason": "Metrics within range"}

    def act(self, decision: dict, context: dict):
        if decision["action"] != "none":
            self.store.propose_action(
                self.name,
                decision["action"],
                decision["utility"],
                decision
            )
            self.publish("scaling_proposal", decision, priority=2)

    def execute_scale_up(self, count=1):
        self.simulator.scale_up(count)
        self.last_scale_time = time.time()
        self.store.add_alert("info", f"Scaled UP → {self.simulator.instance_count} instances", self.name)

    def execute_scale_down(self, count=1):
        self.simulator.scale_down(count)
        self.last_scale_time = time.time()
        self.store.add_alert("info", f"Scaled DOWN → {self.simulator.instance_count} instances", self.name)
