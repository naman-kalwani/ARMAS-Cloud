"""
Cost Agent
Monitors operational cost and proposes cost-saving actions.
Estimates financial impact of proposed scaling actions.
"""
from core.base_agent import BaseAgent


class CostAgent(BaseAgent):
    """
    Monitors operational cost and proposes cost-saving actions.
    Estimates financial impact of proposed scaling actions.
    """
    def __init__(self, simulator):
        super().__init__("CostAgent", interval=5.0)
        self.simulator = simulator
        self.cost_per_instance = 0.096  # $/hr
        self.budget_limit_per_hour = 0.50

    def perceive(self) -> dict:
        metrics = self.store.get_latest_metrics() or {}
        metrics["current_hourly_cost"] = self.simulator.instance_count * self.cost_per_instance
        return metrics

    def decide(self, context: dict) -> dict:
        instances = context.get("instance_count", 1)
        cpu = context.get("cpu", 0)
        hourly_cost = instances * self.cost_per_instance
        cost_ratio = hourly_cost / self.budget_limit_per_hour

        if cost_ratio > 0.85 and cpu < 60:
            utility = round(0.5 * cost_ratio + 0.5 * (1 - cpu / 100), 3)
            return {
                "action": "scale_down",
                "utility": utility,
                "reason": f"Cost ${hourly_cost:.3f}/hr is {cost_ratio*100:.0f}% of budget",
                "cost_impact": f"-${self.cost_per_instance:.3f}/hr if scaled down"
            }

        if cost_ratio > 1.0:
            self.store.add_alert("critical", f"BUDGET EXCEEDED: ${hourly_cost:.3f}/hr", self.name)

        return {"action": "none", "utility": 0.0, "reason": f"Cost normal: ${hourly_cost:.3f}/hr"}

    def act(self, decision: dict, context: dict):
        self.publish("cost_update", {
            "hourly_cost": context.get("current_hourly_cost", 0),
            "total_cost": context.get("total_cost", 0),
            "instances": context.get("instance_count", 1)
        })
        if decision["action"] != "none":
            self.store.propose_action(self.name, decision["action"], decision["utility"], decision)
