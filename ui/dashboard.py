"""
ARMAS Dashboard
Main dashboard layout and rendering logic
"""
import streamlit as st
import time

from ui.styles import apply_custom_styles
from ui.components import (
    render_sidebar,
    render_kpi_row,
    render_tier_indicator,
    render_metrics_tab,
    render_agents_tab,
    render_decisions_tab,
    render_events_tab
)


def configure_page():
    """Configure the Streamlit page settings."""
    st.set_page_config(
        page_title="ARMAS - Autonomic Cloud Framework",
        page_icon="☁️",
        layout="wide",
        initial_sidebar_state="expanded"
    )


def render_dashboard(system, store):
    """
    Main dashboard rendering function.
    
    Args:
        system: ARMASSystem instance
        store: EventStore instance
    """
    # Apply custom styles
    apply_custom_styles()
    
    # Render sidebar and get refresh rate
    refresh_rate = render_sidebar(system, store)
    
    # Main dashboard header
    st.markdown("# ☁️ ARMAS — Autonomic Cloud Resource Management")
    
    # System tier indicator
    render_tier_indicator(system)
    
    # Get latest metrics
    metrics = store.get_latest_metrics()
    if not metrics:
        st.info("⏳ Warming up agents... please wait 3 seconds")
        time.sleep(3)
        st.rerun()
    
    # KPI Row
    render_kpi_row(metrics)
    
    st.divider()
    
    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Live Metrics", "🤖 Agent Intelligence", "⚖️ Decision Arbitration", "📋 Event Log"
    ])
    
    with tab1:
        render_metrics_tab(store)
    
    with tab2:
        render_agents_tab(system.agents, store, system)
    
    with tab3:
        render_decisions_tab(store)
    
    with tab4:
        render_events_tab(store)
    
    # Auto-refresh
    time.sleep(refresh_rate)
    st.rerun()
