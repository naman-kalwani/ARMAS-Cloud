"""
Policy Agent
Enforces organizational policies:
- Budget constraints
- SLA priorities
- Min/max instance limits
Validates and filters proposals from other agents.
"""
from core.base_agent import BaseAgent


class PolicyAgent(BaseAgent):
    """
    Enforces organizational policies:
    - Budget constraints
    - SLA priorities
    - Min/max instance limits
    Validates and filters proposals from other agents.
    """
    def __init__(self):
        super().__init__("PolicyAgent", interval=4.0)
        self.policies = {
            "max_instances": 6,
            "min_instances": 1,
            "budget_limit_hourly": 0.60,
            "sla_priority": "high",   # high / medium / low
            "cost_priority": "medium"
        }

    def perceive(self) -> dict:
        metrics = self.store.get_latest_metrics() or {}
        proposals = self.store.get_proposals()
        return {"metrics": metrics, "proposals": proposals}

    def decide(self, context: dict) -> dict:
        violations = []
        metrics = context.get("metrics", {})
        instances = metrics.get("instance_count", 1)
        hourly_cost = instances * 0.096

        if instances >= self.policies["max_instances"]:
            violations.append(f"Instance limit reached ({instances}/{self.policies['max_instances']})")
        if hourly_cost > self.policies["budget_limit_hourly"]:
            violations.append(f"Budget exceeded: ${hourly_cost:.3f}/hr > ${self.policies['budget_limit_hourly']}/hr")

        return {"violations": violations, "policies": self.policies}

    def act(self, decision: dict, context: dict):
        for v in decision["violations"]:
            self.store.add_alert("warning", f"Policy Violation: {v}", self.name)
            self.publish("policy_violation", {"violation": v}, priority=3)

    def validate_action(self, action: str, metrics: dict) -> tuple[bool, str]:
        """Returns (allowed, reason)"""
        instances = metrics.get("instance_count", 1)
        if action == "scale_up" and instances >= self.policies["max_instances"]:
            return False, f"Max instances ({self.policies['max_instances']}) reached"
        if action == "scale_down" and instances <= self.policies["min_instances"]:
            return False, f"Min instances ({self.policies['min_instances']}) reached"
        return True, "Policy OK"
