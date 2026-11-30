# Architecture

```mermaid
flowchart TD
  Dev[Developer] -->|git push| GH[GitHub]
  GH -->|webhook| J[Jenkins CI]
  J -->|test, Sonar, build, Trivy| D[Docker Registry]
  J -->|update image tag| GH
  GH -->|watch k8s/| A[ArgoCD GitOps]
  A -->|sync| K[Kubernetes Cluster]
  D --> K
  TF[Terraform] -->|provision AWS VPC + EC2| K
  AN[Ansible] -->|install Docker/K8s, configure| K
  K --> P[Prometheus] --> G[Grafana]
  K --> F[Fluentd] --> E[Elasticsearch] --> KB[Kibana]
  K -->|NodePort 30080 / Ingress| U[End User]
```

```
Developer -> GitHub -> Jenkins -> Docker -> Kubernetes -> Monitoring -> Logging -> End User
```
Paste the mermaid block into https://mermaid.live to export a PNG for the report.
