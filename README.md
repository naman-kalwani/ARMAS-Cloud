# ☁️ ARMAS — Autonomic Rule-based Multi-Agent System

A **cloud resource management prototype** that demonstrates autonomous decision-making using a multi-agent architecture. The system simulates cloud infrastructure scenarios (traffic spikes, faults, cost overruns) and employs cooperative agents to maintain SLA compliance while optimizing costs.


---

## 📋 Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Components](#components)
  - [Core Layer](#core-layer)
  - [Agents Layer](#agents-layer)
  - [UI Layer](#ui-layer)
- [Installation](#installation)
- [Usage](#usage)
- [Workload Scenarios](#workload-scenarios)

---

## Overview

ARMAS implements a **Blackboard Architecture** where multiple specialized agents monitor, analyze, and act on cloud infrastructure metrics. The core novelty is the **Decision Resolver Agent** which uses a three-tier priority system:

| Tier             | Status                 | Behavior                                                     |
| ---------------- | ---------------------- | ------------------------------------------------------------ |
| 🔴 **EMERGENCY** | SLA actively breaching | Performance wins unconditionally — cost agent overridden     |
| 🟡 **WARNING**   | Metrics degrading      | Dynamic weights based on time, breach history, cost pressure |
| 🟢 **HEALTHY**   | System stable          | Cost optimization is safe — scale down, save budget          |

---

## Key Features

- **Real-time Simulation** — Generates realistic CPU, memory, response time, and error rate metrics
- **Multi-Agent Coordination** — Six specialized agents working cooperatively
- **Dynamic Weight Arbitration** — Weights shift based on SLA breaches, business hours, and cost pressure
- **Policy Enforcement** — Organizational constraints (min/max instances, budget limits)
- **Interactive Dashboard** — Streamlit-based UI with live metrics and agent visualization
- **Event-Driven Architecture** — Blackboard/event store pattern for agent communication

---

## Architecture

```
┌────────────────────────────────────────────────────────────────────┐
│                        ARMAS Dashboard (Streamlit)                 │
└────────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌────────────────────────────────────────────────────────────────────┐
│                         Event Store (Blackboard)                   │
│  • Metrics History  • Agent Proposals  • Decisions  • Alerts       │
└────────────────────────────────────────────────────────────────────┘
         │              │              │              │
         ▼              ▼              ▼              ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  Monitoring  │ │   Scaling    │ │    Cost      │ │    Fault     │
│    Agent     │ │    Agent     │ │    Agent     │ │   Recovery   │
│              │ │              │ │              │ │    Agent     │
│ Perceive →   │ │ Proposes     │ │ Proposes     │ │ Proposes     │
│ Decide →     │ │ scale_up/    │ │ scale_down   │ │ restart      │
│ Publish      │ │ scale_down   │ │ when costly  │ │ on faults    │
└──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────┐
                    │    Decision Resolver Agent   │
                    │    (Three-Tier Arbitration)  │
                    │                              │
                    │  • Collect proposals         │
                    │  • Apply dynamic weights     │
                    │  • Validate via Policy Agent │
                    │  • Execute winning action    │
                    └──────────────────────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────┐
                    │     Workload Simulator       │
                    │  (Cloud Infrastructure)      │
                    └──────────────────────────────┘
```

---

## Project Structure

```
cloud-multi-agent/
├── app.py                 # Main entry point — ARMASSystem class
├── pyproject.toml         # Project dependencies
├── README.md              # This file
│
├── core/                  # Core framework components
│   ├── __init__.py
│   ├── base_agent.py      # Abstract base class for all agents
│   ├── event_store.py     # Singleton blackboard for agent communication
│   └── simulator.py       # Cloud workload simulator
│
├── agents/                # Specialized agents
│   ├── __init__.py
│   ├── agents.py          # Re-exports all agents
│   ├── monitoring_agent.py
│   ├── scaling_agent.py
│   ├── cost_agent.py
│   ├── fault_recovery_agent.py
│   ├── policy_agent.py
│   └── decision_resolver_agent.py  # Core novelty
│
└── ui/                    # Streamlit dashboard
    ├── __init__.py
    ├── dashboard.py       # Main dashboard layout
    ├── components.py      # Reusable UI components
    └── styles.py          # Styling and theming
```

---

## Components

### Core Layer

| File               | Description                                                                                                                                                       |
| ------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **base_agent.py**  | Abstract `BaseAgent` class implementing the **Perceive → Decide → Act** loop. All agents inherit from this and run in daemon threads with configurable intervals. |
| **event_store.py** | Singleton **Blackboard** (shared memory) pattern. Stores metrics history, agent proposals, decision logs, and alerts. Thread-safe with locks.                     |
| **simulator.py**   | Generates realistic cloud metrics (CPU, memory, response time, error rate, cost). Supports 5 scenarios with configurable parameters. Tracks SLA compliance.       |

### Agents Layer

| Agent                     | Interval | Responsibility                                                                                                   |
| ------------------------- | -------- | ---------------------------------------------------------------------------------------------------------------- |
| **MonitoringAgent**       | 2s       | Collects metrics from simulator, publishes to event store, raises alerts for threshold breaches                  |
| **ScalingAgent**          | 4s       | Proposes `scale_up` when CPU > 78% or response > 600ms; proposes `scale_down` when CPU < 25%                     |
| **CostAgent**             | 5s       | Monitors hourly cost vs budget limit ($0.50/hr); proposes scale-down when cost > 85% of budget                   |
| **FaultRecoveryAgent**    | 3s       | Detects faults via error rate > 10% or combined thresholds; proposes `restart_instance` after consecutive faults |
| **PolicyAgent**           | 4s       | Enforces constraints: max 6 instances, min 1 instance, budget limits. Validates/rejects proposals.               |
| **DecisionResolverAgent** | 5s       | **CORE NOVELTY** — Three-tier arbitration. Computes weighted scores, selects winning action, executes it.        |

#### Decision Resolver Formula (Tier 2 & 3):

```
final_score = w_perf × perf_utility + w_cost × cost_utility + w_fault × fault_utility
```

Weights sum to 1.0 and adapt every cycle based on:

- **Time of day** — Business hours (9-18) boost performance weight
- **Breach history** — Recent SLA violations boost performance weight
- **Cost pressure** — Approaching budget limit boosts cost weight

### UI Layer

| File              | Description                                                                                        |
| ----------------- | -------------------------------------------------------------------------------------------------- |
| **dashboard.py**  | Main Streamlit layout with tabs: Live Metrics, Agent Intelligence, Decision Arbitration, Event Log |
| **components.py** | Reusable components: sidebar controls, KPI row, tier indicator, Plotly charts, agent cards         |
| **styles.py**     | Color schemes, chart styling, tier-based colors (🔴🟡🟢), CSS customizations                       |

---

## Installation

### Prerequisites

- Python 3.10+
- pip or uv (recommended)

### Setup

```bash
# Clone the repository
cd cloud-multi-agent

# Create virtual environment
python -m venv .venv

# Activate (Windows)
.\.venv\Scripts\Activate.ps1

# Activate (Linux/Mac)
source .venv/bin/activate

# Install dependencies
pip install streamlit plotly pandas
# OR with pyproject.toml:
pip install -e .
```

---

## Usage

### Run the Dashboard

```bash
streamlit run app.py
```

The dashboard will open at `http://localhost:8501`

### Dashboard Features

1. **Control Panel (Sidebar)**
   - Switch between workload scenarios
   - Manual scale up/down and restart controls
   - View live dynamic weights

2. **System Tier Indicator**
   - Shows current tier: 🔴 EMERGENCY, 🟡 WARNING, or 🟢 HEALTHY

3. **KPI Row**
   - CPU, Memory, Response Time, Error Rate, Instance Count, SLA Compliance

4. **Live Metrics Tab**
   - Real-time charts for CPU, Memory, Response Time, Error Rate
   - Instance count and cumulative cost trends

5. **Agent Intelligence Tab**
   - Status cards for each agent with current proposals

6. **Decision Arbitration Tab**
   - Decision history log showing which agent won and why

7. **Event Log Tab**
   - Alert stream with severity levels

---

## Workload Scenarios

| Scenario          | CPU  | Response | Errors | Description                    |
| ----------------- | ---- | -------- | ------ | ------------------------------ |
| **Normal**        | ~45% | ~180ms   | ~0.5%  | Steady-state workload          |
| **Spike**         | ~88% | ~950ms   | ~3.5%  | Traffic spike — SLA at risk    |
| **Fault**         | ~35% | ~2800ms  | ~22%   | Instance failure — high errors |
| **Underutilized** | ~12% | ~95ms    | ~0.1%  | Over-provisioned — cost waste  |
| **Recovery**      | ~60% | ~320ms   | ~1.2%  | Post-recovery stabilization    |

---

## Technologies Used

- **Python 3.10+** — Core language
- **Streamlit** — Dashboard framework
- **Plotly** — Interactive charts
- **Pandas** — Data manipulation
- **Threading** — Agent concurrency

---

## Demo Scenarios (use sidebar)

| Scenario          | What it shows                                         |
| ----------------- | ----------------------------------------------------- |
| **normal**        | Steady state — no agent action needed                 |
| **spike**         | CPU 88%+ — ScalingAgent proposes scale up             |
| **fault**         | Error rate 22%+ — FaultRecoveryAgent triggers restart |
| **underutilized** | CPU 12%, 4 instances — CostAgent proposes scale down  |
| **recovery**      | Post-fault stabilization                              |

---

## Core Novelty: Dynamic Weight Arbitration

The DecisionResolverAgent computes weights dynamically:

```
final_score = w_perf × perf_utility + w_cost × cost_utility + w_fault × fault_utility

Where weights shift based on:
  - Business hours (9am-6pm) → boost w_perf
  - Recent SLA breaches      → boost w_perf further
  - Cost pressure            → boost w_cost
  - All weights normalized to sum = 1.0
```

This means during a spike at 2pm with 3 recent SLA breaches,
w_perf might be 0.72 vs 0.35 at 2am with no breaches.
