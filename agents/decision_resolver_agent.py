"""
Decision Resolver Agent (CORE NOVELTY)
Three-Tier Dynamic Priority Weight Arbitration

Tier 1 — EMERGENCY (SLA actively breaching RIGHT NOW)
    Performance wins unconditionally. Cost agent is ignored.

Tier 2 — WARNING (metrics degrading but SLA not yet breached)
    Dynamic weights kick in, shifting based on:
    - Time of day (business hours → boost performance)
    - Recent SLA breach history (more breaches → boost performance)
    - Cost pressure (near budget limit → boost cost)

Tier 3 — HEALTHY (everything normal)
    Cost optimization is safe. Scale down, save budget.

Formula (Tier 2 & 3):
    final_score = w_perf * perf_utility + w_cost * cost_utility + w_fault * fault_utility
    weights sum to 1.0 and adapt every arbitration cycle
"""
from datetime import datetime
from core.base_agent import BaseAgent


class DecisionResolverAgent(BaseAgent):
    """
    NOVELTY: Three-Tier Dynamic Priority Weight Arbitration
    """
    def __init__(self, scaling_agent, fault_agent, policy_agent, simulator):
        super().__init__("DecisionResolverAgent", interval=5.0)
        self.scaling_agent = scaling_agent
        self.fault_agent = fault_agent
        self.policy_agent = policy_agent
        self.simulator = simulator

        # Base weights (dynamically adjusted in Tier 2/3)
        self.w_performance = 0.50
        self.w_cost = 0.30
        self.w_fault = 0.20

        self.recent_sla_breaches = 0
        self.arbitration_count = 0
        self.current_tier = "HEALTHY"   # track tier for dashboard display

        # Thresholds
        self.SLA_RESPONSE_LIMIT = 500   # ms — breach threshold
        self.SLA_ERROR_LIMIT = 5.0      # % — breach threshold
        self.WARNING_RESPONSE = 350     # ms — warning zone starts here
        self.WARNING_CPU = 70           # % — warning zone starts here

    def _detect_tier(self, metrics: dict) -> str:
        """
        Traffic light:
          RED    = SLA actively breaching right now
          YELLOW = metrics degrading, heading toward breach
          GREEN  = system healthy
        """
        response_time = metrics.get("response_time", 0)
        error_rate    = metrics.get("error_rate", 0)
        cpu           = metrics.get("cpu", 0)

        # 🔴 EMERGENCY — SLA breaching RIGHT NOW
        if response_time > self.SLA_RESPONSE_LIMIT or error_rate > self.SLA_ERROR_LIMIT:
            return "EMERGENCY"

        # 🟡 WARNING — heading toward breach
        if response_time > self.WARNING_RESPONSE or cpu > self.WARNING_CPU:
            return "WARNING"

        # 🟢 HEALTHY
        return "HEALTHY"

    def _compute_dynamic_weights(self, metrics: dict) -> tuple:
        """
        NOVELTY CORE: Weights shift based on runtime context.
        Only called in WARNING and HEALTHY tiers.
        EMERGENCY tier bypasses this entirely.
        """
        hour = datetime.now().hour
        instances = metrics.get("instance_count", 2)
        hourly_cost = instances * 0.096
        sla_violated = metrics.get("sla_violated", False)

        # Update breach history
        if sla_violated:
            self.recent_sla_breaches = min(10, self.recent_sla_breaches + 1)
        else:
            self.recent_sla_breaches = max(0, self.recent_sla_breaches - 0.5)

        # Factor 1 — time of day
        is_business_hours = 9 <= hour <= 18
        perf_boost = 0.15 if is_business_hours else -0.10

        # Factor 2 — breach history
        breach_boost = min(0.20, self.recent_sla_breaches * 0.02)

        # Factor 3 — cost pressure
        cost_pressure = min(0.15, max(0, (hourly_cost - 0.30) / 0.30) * 0.15)

        w_perf = max(0.20, min(0.75, 0.50 + perf_boost + breach_boost))
        w_cost = max(0.10, min(0.50, 0.30 + cost_pressure - breach_boost * 0.5))
        w_fault = max(0.10, min(0.40, 0.20))

        total = w_perf + w_cost + w_fault
        return round(w_perf/total, 3), round(w_cost/total, 3), round(w_fault/total, 3)

    def perceive(self) -> dict:
        return {
            "proposals": self.store.get_proposals(),
            "metrics": self.store.get_latest_metrics() or {}
        }

    def decide(self, context: dict) -> dict:
        proposals = context["proposals"]
        metrics   = context["metrics"]

        if not proposals:
            return {"selected_action": "none", "reason": "No proposals from agents", "tier": self.current_tier}

        # ── Detect tier ──────────────────────────────────────────────────────
        tier = self._detect_tier(metrics)
        self.current_tier = tier

        # ── TIER 1: EMERGENCY — hard override, cost agent silenced ───────────
        if tier == "EMERGENCY":
            self.w_performance = 0.90
            self.w_cost        = 0.05
            self.w_fault       = 0.05
            w_perf, w_cost, w_fault = 0.90, 0.05, 0.05

            # Alert dashboard
            self.store.add_alert(
                "critical",
                f"🔴 EMERGENCY MODE — SLA breaching. Cost agent overridden. Performance wins.",
                self.name
            )

        # ── TIER 2 & 3: Dynamic weights ──────────────────────────────────────
        else:
            w_perf, w_cost, w_fault = self._compute_dynamic_weights(metrics)
            self.w_performance = w_perf
            self.w_cost        = w_cost
            self.w_fault       = w_fault

        # ── Score every proposal ─────────────────────────────────────────────
        scored = []
        for agent_name, proposal in proposals.items():
            raw_utility = proposal.get("utility", 0.0)

            if agent_name == "ScalingAgent":
                score = w_perf * raw_utility
            elif agent_name == "CostAgent":
                # In EMERGENCY — cost agent's score is nearly zero even if utility is high
                score = w_cost * raw_utility
            elif agent_name == "FaultRecoveryAgent":
                score = w_fault * raw_utility
            else:
                score = 0.1 * raw_utility

            # Policy check
            allowed, policy_reason = self.policy_agent.validate_action(
                proposal.get("action", "none"), metrics
            )
            if not allowed:
                score = 0.0

            scored.append({
                "agent": agent_name,
                "action": proposal.get("action", "none"),
                "raw_utility": raw_utility,
                "weighted_score": round(score, 4),
                "policy_allowed": allowed,
                "policy_reason": policy_reason,
                "reason": proposal.get("reason", "")
            })

        scored.sort(key=lambda x: x["weighted_score"], reverse=True)
        winner = scored[0]

        self.arbitration_count += 1

        return {
            "selected_action": winner["action"],
            "winning_agent": winner["agent"],
            "weighted_score": winner["weighted_score"],
            "all_proposals": scored,
            "weights": {"performance": w_perf, "cost": w_cost, "fault": w_fault},
            "reason": winner["reason"],
            "sla_breach_count": self.recent_sla_breaches,
            "arbitration_id": self.arbitration_count,
            "tier": tier   # 🔴 EMERGENCY / 🟡 WARNING / 🟢 HEALTHY
        }

    def act(self, decision: dict, context: dict):
        if decision.get("selected_action") == "none":
            self.store.clear_proposals()
            return

        action = decision["selected_action"]
        agent  = decision["winning_agent"]
        tier   = decision.get("tier", "HEALTHY")

        tier_icon = {"EMERGENCY": "🔴", "WARNING": "🟡", "HEALTHY": "🟢"}.get(tier, "⚪")

        # Execute the winning action
        if action == "scale_up":
            self.scaling_agent.execute_scale_up()
        elif action == "scale_down":
            self.scaling_agent.execute_scale_down()
        elif action == "restart_instance":
            self.fault_agent.execute_restart()

        # Record the decision with tier info
        self.store.record_decision({
            "action": action,
            "winning_agent": agent,
            "score": decision["weighted_score"],
            "weights": decision["weights"],
            "reason": decision["reason"],
            "arbitration_id": decision["arbitration_id"],
            "tier": tier,
            "instances_after": self.simulator.instance_count
        })

        self.publish("decision_executed", decision, priority=3)
        self.store.clear_proposals()
        self.store.add_alert(
            "info",
            f"{tier_icon} [{tier}] Resolver #{decision['arbitration_id']}: {agent} → {action} (score={decision['weighted_score']})",
            self.name
        )
