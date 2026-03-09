"""
ARMAS - Autonomic Rule-based Multi-Agent System
Main Application Entry Point

UI components are in the ui/ package.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st

from core.event_store import EventStore
from core.simulator import WorkloadSimulator
from agents.agents import (
    MonitoringAgent, ScalingAgent, CostAgent,
    FaultRecoveryAgent, PolicyAgent, DecisionResolverAgent
)
from ui.dashboard import configure_page, render_dashboard


class ARMASSystem:
    """
    Main ARMAS system class that manages all components.
    Encapsulates the multi-agent system initialization and control.
    """
    
    def __init__(self):
        self.simulator = WorkloadSimulator()
        self.event_store = EventStore()
        self.agents = {}
        self.resolver = None
        self._initialized = False
    
    def initialize(self):
        """Initialize all agents and start the system."""
        if self._initialized:
            return
        
        # Create agents
        monitoring = MonitoringAgent(self.simulator)
        scaling = ScalingAgent(self.simulator)
        cost = CostAgent(self.simulator)
        fault = FaultRecoveryAgent(self.simulator)
        policy = PolicyAgent()
        resolver = DecisionResolverAgent(scaling, fault, policy, self.simulator)
        
        # Start all agents
        for agent in [monitoring, scaling, cost, fault, policy, resolver]:
            agent.start()
        
        # Store references
        self.agents = {
            "Monitoring": monitoring,
            "Scaling": scaling,
            "Cost": cost,
            "FaultRecovery": fault,
            "Policy": policy,
            "DecisionResolver": resolver
        }
        self.resolver = resolver
        self._initialized = True
    
    @property
    def is_initialized(self):
        return self._initialized
    
    def get_agent(self, name: str):
        """Get agent by name."""
        return self.agents.get(name)
    
    def set_scenario(self, scenario: str):
        """Change the workload scenario."""
        if scenario != self.simulator.current_scenario:
            self.simulator.set_scenario(scenario)
            return True
        return False
    
    def scale_up(self):
        """Manually trigger scale up."""
        self.simulator.scale_up()
        self.event_store.add_alert("info", "Manual scale up triggered", "Dashboard")
    
    def scale_down(self):
        """Manually trigger scale down."""
        self.simulator.scale_down()
        self.event_store.add_alert("info", "Manual scale down triggered", "Dashboard")
    
    def restart_instance(self):
        """Manually trigger instance restart."""
        self.simulator.restart_instance()
        self.event_store.add_alert("warning", "Manual restart triggered", "Dashboard")
    
    def get_current_tier(self):
        """Get the current system tier from the resolver."""
        if self.resolver:
            return self.resolver.current_tier
        return "UNKNOWN"
    
    def get_current_scenario(self):
        """Get the current workload scenario."""
        return self.simulator.current_scenario
    
    def get_scenario_description(self, scenario: str = None):
        """Get scenario description."""
        scenario = scenario or self.simulator.current_scenario
        return WorkloadSimulator.SCENARIOS.get(scenario, {}).get("description", "")
    
    def get_available_scenarios(self):
        """Get list of available scenarios."""
        return list(WorkloadSimulator.SCENARIOS.keys())
    
    def get_scenario_info(self, scenario: str):
        """Get full scenario information."""
        return WorkloadSimulator.SCENARIOS.get(scenario, {})
    
    def get_weights(self):
        """Get current dynamic weights from resolver."""
        if self.resolver:
            return {
                "performance": self.resolver.w_performance,
                "cost": self.resolver.w_cost,
                "fault": self.resolver.w_fault
            }
        return {"performance": 0, "cost": 0, "fault": 0}
    
    def get_resolver_stats(self):
        """Get resolver statistics."""
        if self.resolver:
            return {
                "sla_breaches": self.resolver.recent_sla_breaches,
                "arbitration_count": self.resolver.arbitration_count
            }
        return {"sla_breaches": 0, "arbitration_count": 0}


def init_session_state():
    """Initialize the system in Streamlit session state."""
    if "initialized" not in st.session_state:
        system = ARMASSystem()
        system.initialize()
        st.session_state.system = system
        st.session_state.store = EventStore()
        st.session_state.initialized = True


def main():
    """Main application entry point."""
    # Configure page (must be first Streamlit command)
    configure_page()
    
    # Initialize system
    init_session_state()
    
    # Get system and store from session state
    system = st.session_state.system
    store = st.session_state.store
    
    # Render the dashboard
    render_dashboard(system, store)


if __name__ == "__main__":
    main()
