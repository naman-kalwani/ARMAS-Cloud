"""
Monitoring Agent
Continuously collects system metrics from the simulator
and publishes them to the event store.
"""
from core.base_agent import BaseAgent


class MonitoringAgent(BaseAgent):
    """
    Continuously collects system metrics from the simulator
    and publishes them to the event store.
    """
    def __init__(self, simulator):
        super().__init__("MonitoringAgent", interval=2.0)
        self.simulator = simulator

    def perceive(self) -> dict:
        return self.simulator.get_metrics()

    def decide(self, context: dict) -> dict:
        alerts = []
        if context["cpu"] > 80:
            alerts.append(("warning", f"High CPU: {context['cpu']}%"))
        if context["memory"] > 85:
            alerts.append(("warning", f"High Memory: {context['memory']}%"))
        if context["response_time"] > 500:
            alerts.append(("critical", f"SLA Breach: Response {context['response_time']}ms > 500ms"))
        if context["error_rate"] > 5:
            alerts.append(("critical", f"High Error Rate: {context['error_rate']}%"))
        if context["cpu"] < 20 and context["instance_count"] > 1:
            alerts.append(("info", f"Low utilization: CPU {context['cpu']}%"))
        return {"alerts": alerts, "metrics": context}

    def act(self, decision: dict, context: dict):
        self.store.publish_metrics(context)
        self.publish("metrics_update", context)
        for level, message in decision["alerts"]:
            self.store.add_alert(level, message, self.name)
            self.publish("alert", {"level": level, "message": message}, priority=2)
