"""
Cloud Workload Simulator
Generates realistic CPU, memory, response time, cost, error rate metrics
Supports: Normal, Spike, Fault, and Underutilization scenarios
"""
import math
import random
import time
from datetime import datetime


class WorkloadSimulator:
    SCENARIOS = {
        "normal": {
            "cpu_base": 45, "cpu_noise": 10,
            "mem_base": 55, "mem_noise": 8,
            "response_base": 180, "response_noise": 40,
            "error_base": 0.5, "instance_count": 2,
            "description": "Normal steady-state workload"
        },
        "spike": {
            "cpu_base": 88, "cpu_noise": 6,
            "mem_base": 82, "mem_noise": 5,
            "response_base": 950, "response_noise": 150,
            "error_base": 3.5, "instance_count": 2,
            "description": "Traffic spike - SLA at risk"
        },
        "fault": {
            "cpu_base": 35, "cpu_noise": 15,
            "mem_base": 40, "mem_noise": 10,
            "response_base": 2800, "response_noise": 500,
            "error_base": 22.0, "instance_count": 1,
            "description": "Instance failure - high error rate"
        },
        "underutilized": {
            "cpu_base": 12, "cpu_noise": 5,
            "mem_base": 20, "mem_noise": 5,
            "response_base": 95, "response_noise": 20,
            "error_base": 0.1, "instance_count": 4,
            "description": "Over-provisioned - cost waste"
        },
        "recovery": {
            "cpu_base": 60, "cpu_noise": 12,
            "mem_base": 65, "mem_noise": 8,
            "response_base": 320, "response_noise": 60,
            "error_base": 1.2, "instance_count": 3,
            "description": "Post-recovery - stabilizing"
        }
    }

    def __init__(self):
        self.current_scenario = "normal"
        self.tick = 0
        self.instance_count = 2
        self.cost_per_instance_per_hour = 0.096  # Azure B2s equivalent
        self.sla_response_threshold = 500  # ms
        self.sla_error_threshold = 5.0    # %
        self.total_cost = 0.0
        self.sla_violations = 0
        self.total_checks = 0

    def set_scenario(self, scenario: str):
        if scenario in self.SCENARIOS:
            self.current_scenario = scenario
            cfg = self.SCENARIOS[scenario]
            self.instance_count = cfg["instance_count"]

    def get_metrics(self) -> dict:
        self.tick += 1
        cfg = self.SCENARIOS[self.current_scenario]

        # Add sine wave to simulate natural fluctuation
        wave = math.sin(self.tick * 0.3) * 5

        cpu = min(98, max(1, cfg["cpu_base"] + wave + random.gauss(0, cfg["cpu_noise"])))
        memory = min(98, max(1, cfg["mem_base"] + random.gauss(0, cfg["mem_noise"])))
        response_time = max(10, cfg["response_base"] + random.gauss(0, cfg["response_noise"]))
        error_rate = max(0, cfg["error_base"] + random.gauss(0, 0.3))
        throughput = max(0, int(1000 / (response_time / 100) + random.gauss(0, 20)))

        # Cost calculation (per 2-second tick = 1/1800 of an hour)
        tick_cost = (self.instance_count * self.cost_per_instance_per_hour) / 1800
        self.total_cost += tick_cost

        # SLA tracking
        self.total_checks += 1
        sla_violated = response_time > self.sla_response_threshold or error_rate > self.sla_error_threshold
        if sla_violated:
            self.sla_violations += 1

        sla_compliance = round(((self.total_checks - self.sla_violations) / self.total_checks) * 100, 2)

        return {
            "cpu": round(cpu, 1),
            "memory": round(memory, 1),
            "response_time": round(response_time, 1),
            "error_rate": round(error_rate, 2),
            "throughput": throughput,
            "instance_count": self.instance_count,
            "cost_per_hour": round(self.instance_count * self.cost_per_instance_per_hour, 4),
            "total_cost": round(self.total_cost, 4),
            "sla_violated": sla_violated,
            "sla_compliance": sla_compliance,
            "scenario": self.current_scenario,
            "scenario_desc": cfg["description"]
        }

    def scale_up(self, count: int = 1):
        self.instance_count = min(8, self.instance_count + count)

    def scale_down(self, count: int = 1):
        self.instance_count = max(1, self.instance_count - count)

    def restart_instance(self):
        # Simulate recovery - temporarily reduce error rate
        if self.current_scenario == "fault":
            self.set_scenario("recovery")
