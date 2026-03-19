const apiBaseInput = document.getElementById("apiBaseUrl");

function getApiBase() {
  return apiBaseInput.value.replace(/\/$/, "");
}

function getNamespace() {
  return document.getElementById("k8sNamespace").value.trim() || null;
}

function renderJson(elementId, data) {
  document.getElementById(elementId).textContent = JSON.stringify(data, null, 2);
}

async function apiRequest(path, options = {}) {
  const response = await fetch(`${getApiBase()}${path}`, {
    headers: {
      "Content-Type": "application/json",
    },
    ...options,
  });

  const data = await response.json();
  return data;
}

async function refreshMetrics() {
  try {
    const data = await apiRequest("/metrics-summary");
    const metrics = data.metrics || {};

    document.getElementById("cpuMetric").textContent = `${metrics.cpu_usage_percent ?? "-"}%`;
    document.getElementById("requestMetric").textContent = `${metrics.request_rate_per_second ?? "-"} req/s`;
    document.getElementById("errorMetric").textContent = `${metrics.error_rate_per_second ?? "-"} err/s`;
    document.getElementById("latencyMetric").textContent = `${metrics.latency_p95_seconds ?? "-"} s`;
    renderJson("metricsOutput", data);
  } catch (error) {
    renderJson("metricsOutput", { success: false, error: error.message });
  }
}

async function ec2Action(action) {
  const payload = {
    instance_id: document.getElementById("ec2InstanceId").value.trim(),
    region_name: document.getElementById("ec2Region").value.trim() || null,
  };

  try {
    const data = await apiRequest(`/ec2/${action}`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
    renderJson("ec2Output", data);
  } catch (error) {
    renderJson("ec2Output", { success: false, error: error.message });
  }
}

async function refreshPods() {
  const namespace = getNamespace();
  const query = namespace ? `?namespace=${encodeURIComponent(namespace)}` : "";

  try {
    const data = await apiRequest(`/pods${query}`);
    renderJson("podsOutput", data);
  } catch (error) {
    renderJson("podsOutput", { success: false, error: error.message });
  }
}

async function restartPod() {
  const payload = {
    pod_name: document.getElementById("podName").value.trim(),
    namespace: getNamespace(),
  };

  try {
    const data = await apiRequest("/pods/restart", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    renderJson("podsOutput", data);
  } catch (error) {
    renderJson("podsOutput", { success: false, error: error.message });
  }
}

async function scaleDeployment() {
  const payload = {
    deployment: document.getElementById("deploymentName").value.trim(),
    replicas: Number(document.getElementById("replicaCount").value),
    namespace: getNamespace(),
  };

  try {
    const data = await apiRequest("/pods/scale", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    renderJson("podsOutput", data);
  } catch (error) {
    renderJson("podsOutput", { success: false, error: error.message });
  }
}

async function triggerHeal() {
  const payload = {
    api_url: document.getElementById("healApiUrl").value.trim(),
    target_pod: document.getElementById("podName").value.trim(),
    deployment: document.getElementById("deploymentName").value.trim(),
    namespace: getNamespace(),
  };

  try {
    const data = await apiRequest("/heal", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    renderJson("healOutput", data);
  } catch (error) {
    renderJson("healOutput", { success: false, error: error.message });
  }
}

document.getElementById("refreshMetricsBtn").addEventListener("click", refreshMetrics);
document.getElementById("ec2StartBtn").addEventListener("click", () => ec2Action("start"));
document.getElementById("ec2StopBtn").addEventListener("click", () => ec2Action("stop"));
document.getElementById("ec2StatusBtn").addEventListener("click", () => ec2Action("status"));
document.getElementById("podsRefreshBtn").addEventListener("click", refreshPods);
document.getElementById("restartPodBtn").addEventListener("click", restartPod);
document.getElementById("scaleDeploymentBtn").addEventListener("click", scaleDeployment);
document.getElementById("healBtn").addEventListener("click", triggerHeal);

refreshMetrics();
refreshPods();
