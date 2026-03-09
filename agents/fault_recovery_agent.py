"""
Fault Recovery Agent
Detects failures via error rate and response time anomalies.
Proposes restart or failover actions.
"""
from core.base_agent import BaseAgent


class FaultRecoveryAgent(BaseAgent):
    """
    Detects failures via error rate and response time anomalies.
    Proposes restart or failover actions.
    """
    def __init__(self, simulator):
        super().__init__("FaultRecoveryAgent", interval=3.0)
        self.simulator = simulator
        self.consecutive_faults = 0
        self.fault_threshold = 2

    def perceive(self) -> dict:
        return self.store.get_latest_metrics() or {}

    def decide(self, context: dict) -> dict:
        error_rate = context.get("error_rate", 0)
        response_time = context.get("response_time", 0)

        is_fault = error_rate > 10 or (error_rate > 5 and response_time > 1500)

        if is_fault:
            self.consecutive_faults += 1
        else:
            self.consecutive_faults = max(0, self.consecutive_faults - 1)

        if self.consecutive_faults >= self.fault_threshold:
            severity = min(1.0, error_rate / 30)
            utility = round(0.8 * severity + 0.2 * (response_time / 3000), 3)
            return {
                "action": "restart_instance",
                "utility": utility,
                "reason": f"Error rate={error_rate}%, Response={response_time}ms — fault detected",
                "consecutive_faults": self.consecutive_faults
            }

        return {"action": "none", "utility": 0.0, "reason": f"System healthy (errors={error_rate}%)"}

    def act(self, decision: dict, context: dict):
        if decision["action"] != "none":
            self.store.propose_action(self.name, decision["action"], decision["utility"], decision)
            self.publish("fault_detected", decision, priority=3)

    def execute_restart(self):
        self.simulator.restart_instance()
        self.consecutive_faults = 0
        self.store.add_alert("warning", "Instance restarted — recovery initiated", self.name)
