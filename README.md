# Task Manager - End-to-End DevOps Pipeline (ENSP461 Capstone)

Flask Task Manager (login, CRUD, REST API, PostgreSQL, responsive UI, Prometheus metrics, JSON logs) wrapped in a full DevOps toolchain.

> **Before you start:** search the repo for `YOUR_DOCKERHUB_USER` and `YOUR_GITHUB_USER` and replace them. Replace all demo passwords.

## Layout
```
app/            Flask source, tests, Dockerfile              (Application, Docker)
docker-compose.yml  app+postgres+prometheus+grafana+EFK      (Docker, Monitoring, Logging)
Jenkinsfile, sonar-project.properties                        (CI, Security)
k8s/            Deployment, Service, ConfigMap, Secret, PVC, HPA, Ingress, RBAC, bluegreen/
ansible/        docker, kubernetes, deploy, configure playbooks
terraform/      root + modules/network + modules/compute (AWS)
monitoring/     prometheus.yml, Grafana dashboard, alerts
logging/        Fluentd config, k8s EFK manifests
gitops/         ArgoCD Application
scripts/        git-workflow, k8s-demo, switch-bluegreen
security/       Sonar + Jenkins compose files, SECURITY.md
docs/           architecture, report template
```

## Phase-by-phase
**0. Run tests locally**
```bash
cd app && pip install -r requirements.txt && pytest --cov=app
```
**1. Git** - `git init && git remote add origin <url>`; run `scripts/git-workflow.sh` to create branches and a merge conflict; screenshot `git log --oneline --graph --all`.

**2. Jenkins** - `docker compose -f security/jenkins-docker-compose.yml up -d`. Install plugins: Git, Pipeline, GitHub, SonarQube Scanner, Docker Pipeline. Add credentials `dockerhub-creds`, `sonar-token`, `github-creds`. Create a Pipeline job from SCM; in GitHub add webhook `http://<jenkins>:8080/github-webhook/`. Install `trivy` and `sonar-scanner` on the agent.

**3. Docker** - `cp .env.example .env && docker compose up -d --build` -> app at http://localhost:5000.

**4. Kubernetes** - `./scripts/k8s-demo.sh` (deploy, scale, rolling update, rollback). App at `http://<node-ip>:30080`. Works on minikube/kind/kubeadm.

**5. Ansible** - edit `ansible/inventory.ini`; `cd ansible && ansible-galaxy collection install kubernetes.core community.general ansible.posix && ansible-playbook site.yml --ask-vault-pass` (copy `vault.yml.example` to `vault.yml` and encrypt first).

**6. Terraform** - `cd terraform && cp terraform.tfvars.example terraform.tfvars && terraform init && terraform plan && terraform apply`. Use output IPs in the Ansible inventory.

**7. Monitoring** - Compose: Grafana http://localhost:3000 (admin/admin), dashboard "Task Manager Overview" auto-provisioned (CPU, memory, container health, app metrics). On k8s: `monitoring/install-k8s-monitoring.sh`.

**8. Logging** - Compose: Fluentd -> Elasticsearch -> Kibana http://localhost:5601 (create data view `taskmanager-*`). On k8s: `kubectl apply -f logging/k8s-fluentd.yaml`.

**9. Security** - see `security/SECURITY.md`. SonarQube: `docker compose -f security/sonarqube-docker-compose.yml up -d`, create token, store in Jenkins.

**10. Blue-Green** - `kubectl apply -f k8s/bluegreen/`; browse :30090 (blue v1); `./scripts/switch-bluegreen.sh green` to cut over; run with `blue` to roll back instantly.

**11. GitOps** - `gitops/install-argocd.sh`; `kubectl apply -f k8s/secret.yaml` once (excluded from sync on purpose); `kubectl apply -f gitops/argocd-application.yaml`. Jenkins commits the new image tag; ArgoCD syncs automatically.

## Bonus features already included
Helm-based monitoring install, Ingress, HPA auto-scaling, unit-test coverage reports, CI security scanning (Trivy + Sonar), alert rules. Easy extras: Slack notifications in Jenkins `post{}`, cloud deploy via Terraform on AWS.

## REST API
`POST /register`, `POST /login` (form) -> session cookie, then `GET/POST /api/tasks`, `GET/PUT/DELETE /api/tasks/<id>`, `GET /health`, `GET /metrics`.

## Notes
Infra/CD files (Jenkins, K8s, Ansible, Terraform, EFK) are provided ready to run, but need your accounts, IPs and credentials, and they must be run and screenshotted by you for the report and demo. The app and its 9 unit tests were verified (97% coverage).
