### Unified SRE Control Plane Dashboard
Unified SRE Control Plane Dashboard is a production-style web application for monitoring, infrastructure control, Kubernetes operations, and lightweight self-healing from a single interface. It brings together FastAPI, Prometheus, Grafana, AWS EC2, and Amazon EKS so an operator can view system health, manage cloud resources, inspect pods, scale workloads, and trigger recovery actions without jumping between multiple tools.

The project is designed to reflect practical Site Reliability Engineering workflows in a simple, understandable way. The backend exposes clean APIs for health checks, metrics summaries, EC2 lifecycle actions, Kubernetes pod and deployment control, and automated healing logic. The frontend provides a lightweight dashboard built with plain HTML, CSS, and JavaScript, making the system easy to run locally and easy to understand.

### This dashboard demonstrates core SRE responsibilities:
monitoring service health and platform metrics
controlling cloud infrastructure
managing Kubernetes workloads
automating basic recovery actions
centralizing operational visibility


### Key Features
FastAPI backend with modular services for AWS, Kubernetes, monitoring, and healing
Prometheus metrics integration for CPU, request rate, error rate, and latency visibility
Grafana-ready monitoring stack for visualization
AWS EC2 instance start, stop, and status operations using boto3
Kubernetes pod listing, pod restart, and deployment scaling using kubectl
Auto-healing endpoint that reacts to health and performance conditions
Plain JavaScript frontend dashboard with a clean operational UI
Action logging for traceability and auditability

## Tech Stack
Backend: FastAPI, Python, boto3, requests
Frontend: HTML, CSS, JavaScript
Cloud: AWS EC2, Amazon EKS
Monitoring: Prometheus, Grafana
Kubernetes Operations: kubectl, Helm
