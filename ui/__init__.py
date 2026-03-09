"""
ARMAS UI Package
Streamlit UI components for the ARMAS dashboard
"""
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
from ui.dashboard import render_dashboard

__all__ = [
    "apply_custom_styles",
    "render_sidebar",
    "render_kpi_row",
    "render_tier_indicator",
    "render_metrics_tab",
    "render_agents_tab",
    "render_decisions_tab",
    "render_events_tab",
    "render_dashboard"
]
