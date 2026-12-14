## GCP K3s Observability Stack 

## 1. Project Overview

The objective of this project is to implement an end-to-end observability stack on a GCP Compute Engine virtual machine.

The implementation covers:

- Kubernetes cluster deployment using K3s.
- Metrics collection using Prometheus.
- Kubernetes container log collection using Grafana Alloy.
- Log aggregation using Loki.
- Distributed trace collection using OpenTelemetry.
- Trace storage using Grafana Tempo.
- Centralized visualization using Grafana.
- Deployment and configuration management using Helm.
- Application containerization using Docker.

## 2. Architecture

```text
                    GCP Compute Engine
                    Ubuntu 24.04 VM
                           |
                          K3s
                           |
                  monitoring namespace
                           |
       +-------------------+-------------------+
       |                   |                   |
   Prometheus           Grafana             Sample API
   (Metrics)          (Dashboard)           (FastAPI)
       |                   |                   |
       |                   |             +-----+-----+
       |                   |             |           |
       |                   |           Logs        Traces
       |                   |             |           |
       |                   |           Alloy       OTel
       |                   |             |        Collector
       |                   |             |           |
       |                   |            Loki       Tempo
       |                   |             |           |
       +-------------------+-------------+-----------+
                           |
                     Grafana Explore
````

### **Observability Data Flow**

**Metrics flow**

Kubernetes infrastructure → Prometheus → Grafana

Prometheus collects Kubernetes and node-level metrics. Grafana queries Prometheus to visualize infrastructure health and resource utilization.

**Logs flow**

Kubernetes Pods → Grafana Alloy → Loki → Grafana

Grafana Alloy discovers Kubernetes pods, collects container logs, and forwards them to Loki. Grafana queries Loki using LogQL.

**Traces flow**

FastAPI Application → OpenTelemetry SDK → OpenTelemetry Collector → Tempo → Grafana

The application generates distributed traces using OpenTelemetry instrumentation. The Collector receives OTLP traces and forwards them to Tempo for storage and querying.

## **3. Technology Stack**

| Technology              | Purpose                       |
| ----------------------- | ----------------------------- |
| Google Cloud Platform   | Cloud infrastructure          |
| Compute Engine          | Virtual machine               |
| Ubuntu 24.04            | Operating system              |
| K3s                     | Kubernetes distribution       |
| Helm                    | Kubernetes package management |
| Docker                  | Application containerization  |
| Python FastAPI          | Sample application            |
| Prometheus              | Metrics collection            |
| Grafana                 | Visualization                 |
| Grafana Alloy           | Kubernetes log collection     |
| Loki                    | Log aggregation               |
| OpenTelemetry Collector | Telemetry processing          |
| Tempo                   | Distributed tracing           |

## **4. Infrastructure Configuration**

| Resource         | Configuration       |
| ---------------- | ------------------- |
| Cloud Provider   | GCP                 |
| VM Name          | monitoring-stack-vm |
| Machine Type     | e2-standard-4       |
| vCPU             | 4                   |
| Memory           | 16 GB               |
| Boot Disk        | 100 GB              |
| Operating System | Ubuntu 24.04        |
| Region           | asia-south1         |
| Zone             | asia-south1-a       |
| Kubernetes       | K3s                 |
| Namespace        | monitoring          |
| Storage Class    | local-path          |

## **5. Project Structure**

```
gcp-k3s-observability-stack/
│
├── app.py
├── Dockerfile
├── requirements.txt
├── python-api.yaml
│
├── prometheus-values.yaml
├── loki-values.yaml
├── alloy-values.yaml
├── otel-values.yaml
├── tempo-values.yaml
├── grafana-values.yaml
│
├── .gitignore
└── README.md
```

### **Configuration Files**

| File                   | Description                                            |
| ---------------------- | ------------------------------------------------------ |
| app.py                 | FastAPI application with OpenTelemetry instrumentation |
| Dockerfile             | Builds the Python application image                    |
| requirements.txt       | Python dependencies                                    |
| python-api.yaml        | Kubernetes Deployment and Service                      |
| prometheus-values.yaml | Prometheus Helm configuration                          |
| loki-values.yaml       | Loki storage and deployment configuration              |
| alloy-values.yaml      | Kubernetes log discovery and forwarding                |
| otel-values.yaml       | OTLP receivers and Tempo exporter                      |
| tempo-values.yaml      | Tempo storage and resource configuration               |
| grafana-values.yaml    | Grafana service, persistence, and datasources          |
| .gitignore             | Excludes local files and credentials                   |

## **6. Installed Chart Versions**

| Component               | Helm Chart                             | Chart Version |
| ----------------------- | -------------------------------------- | ------------- |
| Prometheus              | prometheus-community/prometheus        | 31.2.0        |
| Loki                    | grafana-community/loki                 | 22.0.1        |
| Alloy                   | grafana/alloy                          | 1.16.1        |
| OpenTelemetry Collector | open-telemetry/opentelemetry-collector | 0.184.3       |
| Tempo                   | grafana-community/tempo                | 3.2.2         |
| Grafana                 | grafana-community/grafana              | 15.0.0        |

## **7. Deployment Procedure**

### **Step 1: Create Kubernetes Namespace**

```
kubectl create namespace monitoring
```

### **Step 2: Add Helm Repositories**

```
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts

helm repo add grafana https://grafana.github.io/helm-charts

helm repo add grafana-community https://grafana-community.github.io/helm-charts

helm repo add open-telemetry https://open-telemetry.github.io/opentelemetry-helm-charts

helm repo update
```

### **Step 3: Deploy Prometheus**

```
helm upgrade --install prometheus prometheus-community/prometheus \
  --version 31.2.0 \
  -n monitoring \
  -f prometheus-values.yaml \
  --wait \
  --timeout 10m
```

Prometheus is responsible for collecting Kubernetes infrastructure metrics.

### **Step 4: Deploy Loki**

```
helm upgrade --install loki grafana-community/loki \
  --version 22.0.1 \
  -n monitoring \
  -f loki-values.yaml \
  --wait \
  --timeout 10m
```

Loki stores and provides access to application and Kubernetes container logs.

### **Step 5: Deploy Grafana Alloy**

```
helm upgrade --install alloy grafana/alloy \
  --version 1.16.1 \
  -n monitoring \
  -f alloy-values.yaml \
  --wait \
  --timeout 10m
```

Alloy runs as a DaemonSet and discovers Kubernetes pods to collect container logs.

### **Step 6: Deploy OpenTelemetry Collector**

```
helm upgrade --install otel-collector open-telemetry/opentelemetry-collector \
  --version 0.184.3 \
  -n monitoring \
  -f otel-values.yaml \
  --wait \
  --timeout 10m
```

The Collector receives OTLP data over gRPC and HTTP and forwards traces to Tempo.

### **Step 7: Deploy Tempo**

```
helm upgrade --install tempo grafana-community/tempo \
  --version 3.2.2 \
  -n monitoring \
  -f tempo-values.yaml \
  --wait \
  --timeout 10m
```

Tempo stores and makes distributed traces available for querying.

### **Step 8: Deploy Grafana**

```
helm upgrade --install grafana grafana-community/grafana \
  --version 15.0.0 \
  -n monitoring \
  -f grafana-values.yaml \
  --wait \
  --timeout 10m
```

Grafana connects to Prometheus, Loki, and Tempo as data sources.

<img width="1920" height="1080" alt="Screenshot (101)" src="https://github.com/user-attachments/assets/88ec63cb-6961-43b8-a5bb-dfae4641f2d1" />


<img width="1920" height="1080" alt="Screenshot (102)" src="https://github.com/user-attachments/assets/57bbe8b0-0fd0-44fd-a5c6-7889bf511750" />


### **Step 9: Build the Sample Python Application**

Build the Docker image:

```
docker build -t sample-python-api:v1 .
```

Export the image:

```
docker save sample-python-api:v1 -o sample-python-api.tar
```

Import it into K3s containerd:

```
sudo k3s ctr images import sample-python-api.tar
```

The Kubernetes deployment uses the locally imported image with imagePullPolicy set to Never.

### **Step 10: Deploy the Application**

```
kubectl apply -f python-api.yaml
```

Verify:

```
kubectl get deployments -n monitoring

kubectl get pods -n monitoring

kubectl get services -n monitoring
```

## **8. Sample Python API**

The project uses a FastAPI application instrumented with OpenTelemetry.

### **Application Endpoints**

| Endpoint  | Description                             |
| --------- | --------------------------------------- |
| /health   | Returns application health status       |
| /products | Returns sample product information      |
| /error    | Generates an intentional HTTP 500 error |

The `/error` endpoint is used to generate an error scenario for observability testing.

### **Application Traffic Generation**

Start port forwarding:

```
kubectl port-forward -n monitoring svc/sample-python-api 8000:8000
```

Generate application requests:

```
curl http://localhost:8000/health

curl http://localhost:8000/products

curl http://localhost:8000/error
```

These requests generate application logs and traces.

## **9. Access Grafana**

Start Grafana port forwarding:

```
kubectl port-forward -n monitoring svc/grafana 3000:80
```

Open the following URL:

[http://localhost:3000](http://localhost:3000?utm_source=chatgpt.com)

Retrieve the Grafana admin password from the Kubernetes secret:

```
kubectl get secret grafana -n monitoring \
  -o jsonpath="{.data.admin-password}" | base64 -d

echo
```

Use the configured admin username and the password retrieved from the secret.

### **Configured Data Sources**

| Data Source | Service URL                                                                                                                           |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| Prometheus  | [http://prometheus-server.monitoring.svc.cluster.local](http://prometheus-server.monitoring.svc.cluster.local?utm_source=chatgpt.com) |
| Loki        | [http://loki.monitoring.svc.cluster.local:3100](http://loki.monitoring.svc.cluster.local:3100?utm_source=chatgpt.com)                 |
| Tempo       | [http://tempo.monitoring.svc.cluster.local:3200](http://tempo.monitoring.svc.cluster.local:3200?utm_source=chatgpt.com)               |

<img width="1920" height="1080" alt="Screenshot (103)" src="https://github.com/user-attachments/assets/62d4864a-c931-46de-822a-a9a8de0702e0" />


## **10. Verification and Testing**

### **A. Verify Kubernetes Resources**

```
kubectl get nodes

kubectl get pods -n monitoring

kubectl get svc -n monitoring

kubectl get pvc -n monitoring
```

### **B. Verify Prometheus Metrics**

Port-forward:

```
kubectl port-forward -n monitoring svc/prometheus-server 9090:80
```

Open:

[http://localhost:9090](http://localhost:9090?utm_source=chatgpt.com)

Execute the following PromQL query:

```
up
```
<img width="1920" height="1080" alt="Screenshot (104)" src="https://github.com/user-attachments/assets/44963c64-8ca5-41f5-b9f9-80065f096a83" />

Expected result: Prometheus target status should return 1 for healthy targets.

In Grafana:

1. Open Explore.
2. Select Prometheus.
3. Execute the `up` query.
4. Verify the returned metrics.

### **C. Verify Loki Logs**

In Grafana:

1. Open Explore.
2. Select Loki.
3. Execute the following LogQL query:

```
{namespace="monitoring",pod=~"sample-python-api.*"}
```

Verify application logs, including health checks and the intentional error.
<img width="1920" height="1080" alt="Screenshot (105)" src="https://github.com/user-attachments/assets/8466b83f-9eac-41fb-805c-ebf26db3a6b5" />

### **D. Verify Tempo Traces**

In Grafana:

1. Open Explore.
2. Select Tempo.
3. Search for the service:

```
sample-python-api
```

Verify traces generated by the application endpoints.

Inspect individual traces to understand the request execution and span information.

<img width="1920" height="1080" alt="Screenshot (106)" src="https://github.com/user-attachments/assets/055935b7-f52a-473b-a48f-a9debd38fe5e" />

<img width="1920" height="1080" alt="Screenshot (107)" src="https://github.com/user-attachments/assets/59d9bb93-5646-48a5-b393-868bdf1a1ae1" />

### **E. Verify Resource Utilization**

Node resource usage:

```
kubectl top nodes
```

Pod resource usage:

```
kubectl top pods -n monitoring
```

Persistent volume status:

```
kubectl get pvc -n monitoring
```

## **11. Observed Lab Validation**

The following results were observed during the lab execution:

- All 10 monitoring and application pods were Running and Ready.
- Prometheus targets returned healthy status.
- Loki queries returned sample application logs.
- Tempo returned traces for the sample Python API.
- Grafana successfully connected to Prometheus, Loki, and Tempo.
- Persistent volume claims for Grafana, Prometheus, Loki, and Tempo were Bound.
- Node and pod resource utilization were verified using kubectl top.

## **12. Important Implementation Details**

- The stack runs on a single-node K3s cluster.
- All observability components are deployed in the monitoring namespace.
- Helm is used for component installation and configuration.
- Prometheus, Loki, Tempo, and Grafana use persistent storage.
- Alloy uses a DaemonSet for Kubernetes pod log collection.
- The OpenTelemetry Collector uses OTLP gRPC and HTTP receivers.
- Tempo receives traces through the OTLP gRPC exporter.
- The sample application image is imported directly into K3s containerd.
- Kubernetes services use ClusterIP.
- Grafana is accessed through port forwarding.
- The local-path storage class is used for persistent volumes.

## **13. Security and Limitations**

This is a learning and demonstration environment, not a production high-availability deployment.

- The cluster has a single Kubernetes node.
- Local persistent volumes do not provide node-level storage redundancy.
- Grafana is accessed through port forwarding rather than public service exposure.
- The sample application uses a locally imported container image.
- Production deployments should use secure secret management, TLS, access controls, backups, and highly available infrastructure.
- Credentials and local container image archives should not be committed to GitHub.

