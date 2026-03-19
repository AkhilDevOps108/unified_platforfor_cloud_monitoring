from __future__ import annotations

import json
import subprocess
from typing import Any


def _run_kubectl(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["kubectl", *args], capture_output=True, text=True, check=False)


def _namespace_args(namespace: str | None) -> list[str]:
    return ["-n", namespace] if namespace else []


def _error_result(action: str, completed: subprocess.CompletedProcess[str]) -> dict[str, Any]:
    return {
        "success": False,
        "action": action,
        "return_code": completed.returncode,
        "stdout": completed.stdout.strip(),
        "stderr": completed.stderr.strip(),
    }


def list_pods(namespace: str | None = None) -> dict[str, Any]:
    try:
        completed = _run_kubectl(["get", "pods", *_namespace_args(namespace), "-o", "json"])
    except FileNotFoundError:
        return {"success": False, "action": "list_pods", "error": "kubectl executable not found"}

    if completed.returncode != 0:
        return _error_result("list_pods", completed)

    try:
        payload = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        return {"success": False, "action": "list_pods", "error": f"invalid kubectl JSON: {exc}"}

    pods = []
    for item in payload.get("items", []):
        pods.append(
            {
                "name": item.get("metadata", {}).get("name"),
                "namespace": item.get("metadata", {}).get("namespace"),
                "status": item.get("status", {}).get("phase"),
                "restarts": sum(
                    container.get("restartCount", 0)
                    for container in item.get("status", {}).get("containerStatuses", [])
                ),
                "node": item.get("spec", {}).get("nodeName"),
            }
        )

    return {"success": True, "action": "list_pods", "pods": pods}


def restart_pod(pod_name: str, namespace: str | None = None) -> dict[str, Any]:
    try:
        completed = _run_kubectl(["delete", "pod", pod_name, *_namespace_args(namespace)])
    except FileNotFoundError:
        return {"success": False, "action": "restart_pod", "error": "kubectl executable not found"}

    if completed.returncode != 0:
        return _error_result("restart_pod", completed)

    return {
        "success": True,
        "action": "restart_pod",
        "pod_name": pod_name,
        "namespace": namespace or "default",
        "message": completed.stdout.strip() or "Pod deleted and will be recreated by its controller.",
    }


def scale_deployment(deployment: str, replicas: int, namespace: str | None = None) -> dict[str, Any]:
    try:
        completed = _run_kubectl(
            ["scale", "deployment", deployment, f"--replicas={replicas}", *_namespace_args(namespace)]
        )
    except FileNotFoundError:
        return {"success": False, "action": "scale_deployment", "error": "kubectl executable not found"}

    if completed.returncode != 0:
        return _error_result("scale_deployment", completed)

    return {
        "success": True,
        "action": "scale_deployment",
        "deployment": deployment,
        "namespace": namespace or "default",
        "replicas": replicas,
        "message": completed.stdout.strip(),
    }
