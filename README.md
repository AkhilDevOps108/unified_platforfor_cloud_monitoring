# 🖥️ Unified SRE Control Plane Dashboard

A production-style web application for **monitoring, infrastructure control, Kubernetes operations, and self-healing** — all from a single interface. Stop jumping between AWS Console, kubectl, Grafana, and PagerDuty. One dashboard to rule them all.

![Python](https://img.shields.io/badge/Python-54%25-blue)
![JavaScript](https://img.shields.io/badge/JavaScript-17%25-yellow)
![HTML/CSS](https://img.shields.io/badge/HTML%2FCSS-29%25-orange)
![License](https://img.shields.io/badge/License-MIT-green)

## 🎯 What It Does

| Capability | Description |
|-----------|-------------|
| **📊 Metrics Dashboard** | Real-time CPU, request rate, error rate, and P95 latency from Prometheus |
| **☁️ EC2 Control** | Start, stop, and check status of AWS EC2 instances directly from the UI |
| **🐳 Kubernetes Ops** | List pods, restart individual pods, scale deployments up/down |
| **🩹 Auto-Healing** | One-click healing that checks API health + metrics, then auto-restarts pods or scales deployments |
| **📝 Action Logging** | Every action is logged with timestamp, payload, and result for audit trails |

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend Dashboard                        │
│              (HTML + CSS + JavaScript)                       │
│                                                             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌───────────────┐  │
│  │ Metrics  │ │ EC2      │ │ K8s Pods │ │ Self-Healing  │  │
│  │ Panel    │ │ Controls │ │ Manager  │ │ Trigger       │  │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └──────┬────────┘  │
└───────┼────────────┼────────────┼───────────────┼───────────┘
        │            │            │               │
        │       REST API (FastAPI)                │
        ▼            ▼            ▼               ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Backend                            │
│                    (main.py)                                  │
│                                                              │
│  ┌──────────────┐ ┌──────────┐ ┌───────┐ ┌──────────────┐  │
│  │ monitoring.py│ │  aws.py  │ │k8s.py │ │  healer.py   │  │
│  │ Prometheus   │ │  boto3   │ │kubectl│ │ Auto-recover │  │
│  │ PromQL       │ │  EC2 API │ │ CLI   │ │ Logic        │  │
│  └──────┬───────┘ └────┬─────┘ └───┬───┘ └──────┬───────┘  │
└─────────┼──────────────┼───────────┼────────────┼───────────┘
          │              │           │            │
          ▼              ▼           ▼            ▼
   ┌────────────┐  ┌──────────┐  ┌───────┐  (combines metrics
   │ Prometheus │  │ AWS EC2  │  │  EKS  │   + k8s actions)
   │ + Grafana  │  │          │  │       │
   └────────────┘  └──────────┘  └───────┘
```

### How Self-Healing Works

The `/heal` endpoint implements a lightweight SRE auto-recovery workflow:

```
1. Check API health (GET /health)
      │
      ├── API down + target pod specified?
      │         └── YES → kubectl delete pod (triggers restart)
      │
2. Query Prometheus for live metrics
      │
      ├── P95 latency > 1.0s  OR  CPU > 80%?
      │         └── YES → kubectl scale deployment --replicas=2
      │
3. Return actions taken + metrics snapshot
```

No action is taken if everything is healthy — the healer only acts when thresholds are breached.

## 📁 Project Structure

```
unified_platform_for_cloud_monitoring/
├── README.md
├── backend/
│   ├── main.py              # FastAPI app — all API endpoints + action logging
│   ├── monitoring.py        # Prometheus PromQL queries (CPU, request rate, errors, latency)
│   ├── aws.py               # AWS EC2 controller (start/stop/status via boto3)
│   ├── k8s.py               # Kubernetes operations (list pods, restart, scale via kubectl)
│   ├── healer.py            # Auto-healing logic (metrics-driven pod restart + scaling)
│   ├── requirements.txt     # Python dependencies
│   └── actions.log          # Audit trail of all operations
└── frontend/
    ├── index.html           # Dashboard layout
    ├── style.css            # Dark-themed operational UI
    └── app.js               # API calls and dynamic UI updates
```

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Backend** | FastAPI + Python | REST API with Pydantic validation, CORS, structured logging |
| **Cloud** | AWS EC2 (boto3) | Instance lifecycle management (start/stop/status) |
| **Containers** | Kubernetes (kubectl) | Pod listing, pod restart, deployment scaling |
| **Monitoring** | Prometheus + Grafana | PromQL queries for CPU, request rate, error rate, P95 latency |
| **Frontend** | HTML + CSS + JavaScript | Lightweight operational dashboard (no framework overhead) |
| **Logging** | Python logging → `actions.log` | Full audit trail of every action with timestamps |

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check — returns `{"status": "ok"}` |
| `GET` | `/metrics-summary` | CPU, request rate, error rate, P95 latency from Prometheus |
| `POST` | `/ec2/start` | Start an EC2 instance |
| `POST` | `/ec2/stop` | Stop an EC2 instance |
| `POST` | `/ec2/status` | Get current state of an EC2 instance |
| `GET` | `/pods` | List all pods (optional `?namespace=`) |
| `POST` | `/pods/restart` | Delete a pod (controller recreates it) |
| `POST` | `/pods/scale` | Scale a deployment to N replicas (1–20) |
| `POST` | `/heal` | Auto-healing: check health + metrics → restart/scale if needed |

## ⚙️ Setup

### Prerequisites

- Python 3.11+
- AWS credentials configured (`aws configure` or environment variables)
- `kubectl` configured with access to your EKS cluster
- Prometheus running (default: `http://localhost:9090`)
- (Optional) Grafana for visualization

### Installation

```bash
# 1. Clone the repo
git clone https://github.com/AkhilDevOps108/unified_platforfor_cloud_monitoring.git
cd unified_platforfor_cloud_monitoring

# 2. Install backend dependencies
cd backend
pip install -r requirements.txt

# 3. Start the backend
uvicorn main:app --reload --port 8000

# 4. Open the frontend
# Open frontend/index.html in your browser
# Or serve it:
cd ../frontend
python -m http.server 3000
```

Open `http://localhost:3000` for the dashboard, `http://localhost:8000/docs` for the interactive API docs.

## 📋 Example Operations

### Check Metrics
```bash
curl http://localhost:8000/metrics-summary
```
```json
{
  "success": true,
  "metrics": {
    "cpu_usage_percent": 42.15,
    "request_rate_per_second": 128.50,
    "error_rate_per_second": 0.32,
    "latency_p95_seconds": 0.245
  }
}
```

### Start an EC2 Instance
```bash
curl -X POST http://localhost:8000/ec2/start \
  -H "Content-Type: application/json" \
  -d '{"instance_id": "i-0abc123def456"}'
```

### Trigger Auto-Healing
```bash
curl -X POST http://localhost:8000/heal \
  -H "Content-Type: application/json" \
  -d '{
    "api_url": "http://localhost:8000/health",
    "target_pod": "web-server-abc123",
    "deployment": "web-server",
    "namespace": "production"
  }'
```
```json
{
  "success": true,
  "checked": {
    "api_healthy": false,
    "latency_p95_seconds": 2.1,
    "cpu_usage_percent": 85.3
  },
  "actions_taken": [
    {"success": true, "action": "restart_pod", "pod_name": "web-server-abc123"},
    {"success": true, "action": "scale_deployment", "deployment": "web-server", "replicas": 2}
  ],
  "metrics_snapshot": { ... }
}
```

## 🔍 SRE Workflows Demonstrated

This project covers core **Site Reliability Engineering** responsibilities:

| SRE Practice | Implementation |
|-------------|---------------|
| **Monitoring** | Prometheus PromQL queries for the four golden signals (latency, traffic, errors, saturation) |
| **Incident Response** | One-click pod restart and deployment scaling from the dashboard |
| **Infrastructure Control** | EC2 lifecycle management without opening AWS Console |
| **Self-Healing** | Automated recovery based on health checks and metric thresholds |
| **Observability** | Grafana-ready metrics + structured action logging for audit |
| **Toil Reduction** | Common operational tasks accessible via API and UI instead of manual CLI |

## 📸 Screenshots

| Dashboard | Metrics Panel |
|-----------|---------------|
| ![Dashboard](Screenshot%202026-03-19%20112524.png) | ![Metrics](Screenshot%202026-03-19%20112704.png) |

## 📄 License

MIT

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) — Backend framework
- [Prometheus](https://prometheus.io/) — Metrics collection
- [Grafana](https://grafana.com/) — Metrics visualization
- [boto3](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html) — AWS SDK for Python
- [kubectl](https://kubernetes.io/docs/reference/kubectl/) — Kubernetes CLI
