"""
ARMAS UI Components
Reusable Streamlit UI components for the dashboard
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime

from ui.styles import (
    get_tier_color, get_tier_icon, get_action_color, get_alert_style,
    CHART_COLORS, CHART_FILL_COLORS, METRIC_THRESHOLDS
)
from core.simulator import WorkloadSimulator


def render_sidebar(system, store):
    """Render the sidebar with controls and settings."""
    with st.sidebar:
        st.markdown("## ☁️ ARMAS Control Panel")
        st.caption("Autonomic Rule-based Multi-Agent System")
        st.divider()

        # Scenario selector
        st.markdown("### 🎬 Workload Scenario")
        scenario = st.selectbox(
            "Active Scenario",
            options=system.get_available_scenarios(),
            format_func=lambda x: f"{x.upper()} — {system.get_scenario_info(x).get('description', '')}",
            key="scenario_select"
        )
        if system.set_scenario(scenario):
            st.success(f"Switched to: {scenario.upper()}")

        st.divider()
        
        # Manual controls
        st.markdown("### ⚙️ Manual Controls")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("⬆️ Scale Up", type="primary"):
                system.scale_up()
        with col2:
            if st.button("⬇️ Scale Down"):
                system.scale_down()

        if st.button("🔄 Restart Instance", type="secondary"):
            system.restart_instance()

        st.divider()
        
        # Dynamic weights display
        st.markdown("### 🎛️ Dynamic Weights (Live)")
        weights = system.get_weights()
        st.metric("Performance", f"{weights['performance']:.2f}")
        st.metric("Cost", f"{weights['cost']:.2f}")
        st.metric("Fault", f"{weights['fault']:.2f}")
        st.caption("Weights auto-adjust based on SLA breaches & business hours")

        st.divider()
        refresh = st.slider("Refresh Rate (s)", 1, 5, 2)
        st.caption(f"Last refresh: {datetime.now().strftime('%H:%M:%S')}")
        
        return refresh


def render_tier_indicator(system):
    """Render the system tier status indicator."""
    tier = system.get_current_tier()
    tier_color = get_tier_color(tier)
    tier_icon = get_tier_icon(tier)
    scenario = system.get_current_scenario()
    scenario_desc = system.get_scenario_description()
    
    st.markdown(
        f'<div style="background:{tier_color}22; border:1px solid {tier_color}; border-radius:8px; '
        f'padding:8px 16px; margin-bottom:8px; font-weight:600; color:{tier_color}; font-size:0.95rem">'
        f'{tier_icon} System Tier: <b>{tier}</b> &nbsp;|&nbsp; '
        f'Scenario: <b>{scenario.upper()}</b> — {scenario_desc}'
        f'</div>',
        unsafe_allow_html=True
    )


def render_kpi_row(metrics):
    """Render the KPI metrics row."""
    k1, k2, k3, k4, k5, k6 = st.columns(6)

    with k1:
        st.metric("🖥️ CPU Usage", f"{metrics.get('cpu', 0):.1f}%",
                  delta=f"{'⚠️ High' if metrics.get('cpu', 0) > 80 else 'Normal'}")
    with k2:
        st.metric("💾 Memory", f"{metrics.get('memory', 0):.1f}%",
                  delta=f"{'⚠️ High' if metrics.get('memory', 0) > 85 else 'Normal'}")
    with k3:
        rt = metrics.get('response_time', 0)
        st.metric("⏱️ Response Time", f"{rt:.0f}ms",
                  delta=f"{'🔴 SLA Breach' if rt > 500 else '✅ Within SLA'}")
    with k4:
        st.metric("❌ Error Rate", f"{metrics.get('error_rate', 0):.2f}%",
                  delta=f"{'🔴 Critical' if metrics.get('error_rate', 0) > 5 else '✅ Healthy'}")
    with k5:
        st.metric("📦 Instances", f"{metrics.get('instance_count', 0)}",
                  delta=f"${metrics.get('cost_per_hour', 0):.3f}/hr")
    with k6:
        compliance = metrics.get('sla_compliance', 100)
        st.metric("📋 SLA Compliance", f"{compliance:.1f}%",
                  delta=f"{'✅ Good' if compliance > 95 else '⚠️ At Risk'}")


def render_metrics_tab(store):
    """Render the live metrics tab with charts."""
    history = store.get_metrics_history(60)
    if len(history) < 2:
        st.info("Collecting data...")
        return
    
    df = pd.DataFrame(history)

    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=("CPU Utilization (%)", "Memory Usage (%)",
                       "Response Time (ms)", "Error Rate (%)"),
        vertical_spacing=0.12, horizontal_spacing=0.08
    )

    positions = [("cpu", 1, 1), ("memory", 1, 2), ("response_time", 2, 1), ("error_rate", 2, 2)]

    for metric, row, col in positions:
        fig.add_trace(go.Scatter(
            y=df[metric].tolist(), mode="lines",
            fill="tozeroy", fillcolor=CHART_FILL_COLORS[metric],
            line=dict(color=CHART_COLORS[metric], width=2),
            name=metric.replace("_", " ").title(), showlegend=False
        ), row=row, col=col)

        # Threshold line
        fig.add_hline(
            y=METRIC_THRESHOLDS[metric], line_dash="dot",
            line_color="#ff4757", opacity=0.6, row=row, col=col
        )

    fig.update_layout(
        height=420, paper_bgcolor="#0e1117", plot_bgcolor="#1e2130",
        font=dict(color="#8892b0"), margin=dict(t=40, b=20, l=20, r=20)
    )
    fig.update_xaxes(showgrid=False, showticklabels=False)
    fig.update_yaxes(gridcolor="#2d3154", gridwidth=1)
    st.plotly_chart(fig, width='stretch')

    # Cost & Instances charts
    c1, c2 = st.columns(2)
    with c1:
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(
            y=df["instance_count"].tolist(), mode="lines+markers",
            line=dict(color="#2ed573", width=2, shape="hv"),
            marker=dict(size=5), name="Instances", fill="tozeroy",
            fillcolor="rgba(46, 213, 115, 0.13)"
        ))
        fig2.update_layout(
            title="Instance Count Over Time", height=220,
            paper_bgcolor="#0e1117", plot_bgcolor="#1e2130",
            font=dict(color="#8892b0"), margin=dict(t=35, b=10, l=10, r=10),
            yaxis=dict(gridcolor="#2d3154", dtick=1)
        )
        st.plotly_chart(fig2, width='stretch')

    with c2:
        fig3 = go.Figure()
        fig3.add_trace(go.Scatter(
            y=df["total_cost"].tolist(), mode="lines",
            line=dict(color="#ffeaa7", width=2),
            fill="tozeroy", fillcolor="rgba(255, 234, 167, 0.13)", name="Cumulative Cost"
        ))
        fig3.update_layout(
            title="Cumulative Cost ($)", height=220,
            paper_bgcolor="#0e1117", plot_bgcolor="#1e2130",
            font=dict(color="#8892b0"), margin=dict(t=35, b=10, l=10, r=10),
            yaxis=dict(gridcolor="#2d3154", tickprefix="$")
        )
        st.plotly_chart(fig3, width='stretch')


def render_agents_tab(agents, store, system):
    """Render the agent intelligence tab."""
    st.markdown("### 🤖 Agent Status & Proposals")
    proposals = store.get_proposals()

    cols = st.columns(3)
    agent_list = list(agents.items())
    for i, (name, agent) in enumerate(agent_list):
        with cols[i % 3]:
            proposal = proposals.get(f"{name}Agent" if name != "DecisionResolver" else "DecisionResolverAgent", {})
            has_proposal = bool(proposal)
            border = "#2ed573" if has_proposal else "#4f8ef7"
            action = proposal.get("action", "monitoring") if has_proposal else "monitoring"
            utility = proposal.get("utility", 0)

            st.markdown(f"""
            <div class="agent-card" style="border-left-color:{border}">
                <b style="color:#ccd6f6">{name} Agent</b><br>
                <span style="color:#8892b0; font-size:0.8rem">Status: </span>
                <span style="color:#2ed573">● Running</span><br>
                <span style="color:#8892b0; font-size:0.8rem">Action: </span>
                <span style="color:#ffeaa7">{action}</span><br>
                {'<span style="color:#8892b0; font-size:0.8rem">Utility: </span><span style="color:#fd79a8">' + str(utility) + '</span>' if has_proposal else ''}
            </div>
            """, unsafe_allow_html=True)

    # Dynamic Weight Radar
    st.divider()
    st.markdown("### 🎛️ Dynamic Weight Visualization")
    weights = system.get_weights()
    
    fig_radar = go.Figure(go.Scatterpolar(
        r=[weights['performance'], weights['cost'], weights['fault'], weights['performance']],
        theta=["Performance", "Cost", "Fault Recovery", "Performance"],
        fill="toself", fillcolor="rgba(79, 142, 247, 0.27)",
        line=dict(color="#4f8ef7", width=2)
    ))
    fig_radar.update_layout(
        polar=dict(
            bgcolor="#1e2130",
            radialaxis=dict(visible=True, range=[0, 1], gridcolor="#3d4166"),
            angularaxis=dict(gridcolor="#3d4166")
        ),
        paper_bgcolor="#0e1117", font=dict(color="#8892b0"),
        height=300, margin=dict(t=20, b=20)
    )
    st.plotly_chart(fig_radar, width='stretch')
    
    stats = system.get_resolver_stats()
    st.caption(f"SLA breach count (recent): {stats['sla_breaches']:.1f} · Arbitrations: {stats['arbitration_count']}")


def render_decisions_tab(store):
    """Render the decision arbitration tab."""
    st.markdown("### ⚖️ Decision Resolver — Arbitration History")
    decisions = store.get_recent_decisions(15)

    if not decisions:
        st.info("No decisions yet — agents are analyzing...")
        return
    
    for d in reversed(decisions[-8:]):
        action_color = get_action_color(d.get("action", "none"))
        tier = d.get("tier", "HEALTHY")
        tier_color = get_tier_color(tier)
        tier_icon = get_tier_icon(tier)
        weights = d.get("weights", {})
        
        st.markdown(f"""
        <div class="agent-card" style="margin-bottom:8px">
            <div style="display:flex; justify-content:space-between; align-items:center">
                <span style="color:#ccd6f6; font-weight:700">#{d.get('arbitration_id','?')} 
                    <span style="color:{action_color}">→ {d.get('action','?').upper().replace('_',' ')}</span>
                    &nbsp;<span style="background:{tier_color}22; color:{tier_color}; border:1px solid {tier_color}; 
                    border-radius:12px; padding:1px 8px; font-size:0.75rem">{tier_icon} {tier}</span>
                </span>
                <span style="color:#8892b0; font-size:0.8rem">{d.get('timestamp','')}</span>
            </div>
            <div style="margin-top:6px; color:#8892b0; font-size:0.82rem">
                Winner: <span style="color:#a29bfe">{d.get('winning_agent','?')}</span> · 
                Score: <span style="color:#fd79a8">{d.get('score',0):.4f}</span> · 
                Instances after: <span style="color:#2ed573">{d.get('instances_after','?')}</span>
            </div>
            <div style="margin-top:4px; color:#636e72; font-size:0.78rem">
                Weights → Perf: {weights.get('performance',0):.2f} | 
                Cost: {weights.get('cost',0):.2f} | 
                Fault: {weights.get('fault',0):.2f}
            </div>
            <div style="margin-top:4px; color:#74b9ff; font-size:0.8rem">📝 {d.get('reason','')}</div>
        </div>
        """, unsafe_allow_html=True)

    # Arbitration breakdown bar chart
    action_counts = {}
    for d in decisions:
        a = d.get("action", "none")
        action_counts[a] = action_counts.get(a, 0) + 1

    fig_bar = go.Figure(go.Bar(
        x=list(action_counts.keys()),
        y=list(action_counts.values()),
        marker_color=["#2ed573", "#ffeaa7", "#ff4757", "#636e72"][:len(action_counts)],
        text=list(action_counts.values()), textposition="auto"
    ))
    fig_bar.update_layout(
        title="Action Distribution", height=220,
        paper_bgcolor="#0e1117", plot_bgcolor="#1e2130",
        font=dict(color="#8892b0"), margin=dict(t=35, b=10)
    )
    st.plotly_chart(fig_bar, width='stretch')


def render_events_tab(store):
    """Render the event log tab."""
    st.markdown("### 📋 Live Event Log & Alerts")

    alerts = store.get_alerts(15)
    if alerts:
        st.markdown("#### 🚨 Recent Alerts")
        for a in reversed(alerts[-10:]):
            level = a.get("level", "info")
            style = get_alert_style(level)
            st.markdown(f"""
            <div class="agent-card {style['css_class']}">
                {style['icon']} <b style="color:#ccd6f6">[{a.get('timestamp','')}]</b> 
                <span style="color:#8892b0">{a.get('source','')}</span> — 
                <span style="color:#ccd6f6">{a.get('message','')}</span>
            </div>
            """, unsafe_allow_html=True)

    st.divider()
    events = store.get_recent_events(15)
    if events:
        st.markdown("#### 📡 Agent Events")
        event_df = pd.DataFrame(events)[["timestamp", "source", "event_type", "priority"]].iloc[::-1]
        event_df.columns = ["Time", "Agent", "Event Type", "Priority"]
        st.dataframe(event_df, width='stretch', hide_index=True)
