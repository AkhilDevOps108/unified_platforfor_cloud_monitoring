# Unified SRE Control Plane Dashboard

A simple production-style SRE dashboard that combines monitoring, infrastructure control, Kubernetes operations, and lightweight self-healing in one place.

## Project Structure

```text
sre-dashboard/
├── backend/
│   ├── main.py
│   ├── aws.py
│   ├── k8s.py
│   ├── monitoring.py
│   ├── healer.py
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── style.css
└── README.md
```

## Features

- Monitor Prometheus-backed CPU, request rate, error rate, and p95 latency
- Start, stop, and inspect AWS EC2 instances with `boto3`
- List pods, restart pods, and scale deployments with `kubectl`
- Trigger an auto-healing flow based on API health, latency, and CPU
- Log all actions to `backend/actions.log`

## Requirements

- Python 3.10+
- AWS CLI configured with credentials and permissions for EC2
- `kubectl` configured against Minikube, EKS, or another cluster
- Prometheus running and reachable at `http://localhost:9090`

## Backend Setup

1. Create and activate a virtual environment.

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Run the FastAPI server.

```powershell
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

3. Open the API docs.

```text
http://localhost:8000/docs
```

## Frontend Setup

Serve the frontend directory with any static file server.

```powershell
cd frontend
python -m http.server 5500
```

Open:

```text
http://localhost:5500
```

The dashboard defaults to `http://localhost:8000` for the backend API, and you can change that in the top-right input.

## API Endpoints

### Health and Metrics

- `GET /health`
- `GET /metrics-summary`

### EC2 Control

- `POST /ec2/start`
- `POST /ec2/stop`
- `POST /ec2/status`

Example:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8000/ec2/status `
  -ContentType "application/json" `
  -Body '{"instance_id":"i-0123456789abcdef0","region_name":"ap-south-1"}'
```

### Kubernetes Control

- `GET /pods`
- `POST /pods/restart`
- `POST /pods/scale`

Examples:

```powershell
Invoke-RestMethod -Uri "http://localhost:8000/pods?namespace=default"
```

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8000/pods/restart `
  -ContentType "application/json" `
  -Body '{"pod_name":"my-app-5d7f8c7ff7-abcde","namespace":"default"}'
```

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8000/pods/scale `
  -ContentType "application/json" `
  -Body '{"deployment":"my-app","replicas":3,"namespace":"default"}'
```

### Auto-Healing

- `POST /heal`

Example:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8000/heal `
  -ContentType "application/json" `
  -Body '{"api_url":"http://localhost:8000/health","target_pod":"my-app-5d7f8c7ff7-abcde","deployment":"my-app","namespace":"default"}'
```

## Auto-Healing Logic

- If the target API health check fails, the backend tries to restart the specified pod.
- If p95 latency is above `1.0s` or CPU usage is above `80%`, the backend scales the deployment to `2` replicas.
- If nothing is unhealthy, the endpoint reports that no action was required.

## Notes

- The Kubernetes module uses `subprocess` and `kubectl` intentionally to keep things simple.
- The monitoring queries assume common Prometheus metric names such as `http_requests_total` and `http_request_duration_seconds_bucket`.
- If your metrics use different labels or names, update the PromQL in `backend/monitoring.py`.
