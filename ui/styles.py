"""
ARMAS UI Styles
Custom CSS styling for the Streamlit dashboard
"""
import streamlit as st


CUSTOM_CSS = """
<style>
    .main { background-color: #0e1117; }
    .metric-card {
        background: linear-gradient(135deg, #1e2130, #252840);
        border: 1px solid #3d4166;
        border-radius: 12px;
        padding: 16px 20px;
        margin: 4px;
    }
    .metric-value { font-size: 2rem; font-weight: 700; color: #fff; }
    .metric-label { font-size: 0.8rem; color: #8892b0; text-transform: uppercase; letter-spacing: 1px; }
    .agent-card {
        background: #1a1d2e;
        border-left: 3px solid #4f8ef7;
        border-radius: 8px;
        padding: 10px 14px;
        margin: 4px 0;
        font-size: 0.85rem;
    }
    .alert-critical { border-left-color: #ff4757 !important; }
    .alert-warning  { border-left-color: #ffa502 !important; }
    .alert-info     { border-left-color: #2ed573 !important; }
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        font-weight: 600;
        border: none;
        padding: 8px 0;
    }
    .decision-badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 0.78rem;
        font-weight: 600;
        background: #2ed57333;
        color: #2ed573;
        border: 1px solid #2ed573;
    }
    div[data-testid="metric-container"] {
        background: #1e2130;
        border: 1px solid #3d4166;
        border-radius: 10px;
        padding: 10px;
    }
    .stTabs [data-baseweb="tab"] { font-size: 0.9rem; font-weight: 600; }
    h1, h2, h3 { color: #ccd6f6 !important; }
</style>
"""


# Color mappings for consistent theming
TIER_COLORS = {
    "EMERGENCY": "#ff4757",
    "WARNING": "#ffa502",
    "HEALTHY": "#2ed573"
}

TIER_ICONS = {
    "EMERGENCY": "🔴",
    "WARNING": "🟡",
    "HEALTHY": "🟢"
}

ACTION_COLORS = {
    "scale_up": "#2ed573",
    "scale_down": "#ffeaa7",
    "restart_instance": "#ff4757",
    "none": "#636e72"
}

CHART_COLORS = {
    "cpu": "#4f8ef7",
    "memory": "#a29bfe",
    "response_time": "#fd79a8",
    "error_rate": "#ff7675"
}

CHART_FILL_COLORS = {
    "cpu": "rgba(79, 142, 247, 0.13)",
    "memory": "rgba(162, 155, 254, 0.13)",
    "response_time": "rgba(253, 121, 168, 0.13)",
    "error_rate": "rgba(255, 118, 117, 0.13)"
}

METRIC_THRESHOLDS = {
    "cpu": 80,
    "memory": 85,
    "response_time": 500,
    "error_rate": 5
}

ALERT_LEVELS = {
    "critical": {"icon": "🔴", "css_class": "alert-critical"},
    "warning": {"icon": "🟡", "css_class": "alert-warning"},
    "info": {"icon": "🟢", "css_class": "alert-info"},
    "error": {"icon": "🔴", "css_class": "alert-critical"}
}


def apply_custom_styles():
    """Apply custom CSS styles to the Streamlit app."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def get_tier_color(tier: str) -> str:
    """Get color for a system tier."""
    return TIER_COLORS.get(tier, "#636e72")


def get_tier_icon(tier: str) -> str:
    """Get icon for a system tier."""
    return TIER_ICONS.get(tier, "⚪")


def get_action_color(action: str) -> str:
    """Get color for an action type."""
    return ACTION_COLORS.get(action, "#4f8ef7")


def get_alert_style(level: str) -> dict:
    """Get icon and CSS class for an alert level."""
    return ALERT_LEVELS.get(level, {"icon": "⚪", "css_class": "alert-info"})
