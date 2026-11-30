# Technical Report (max 20 pages) - fill in & export to PDF
1. **Problem Statement** - manual deployments are slow/error-prone...
2. **Objectives** - the 11 phases from the assignment
3. **Architecture** - diagram from `docs/architecture.md`, component description
4. **Tools Used** - Git/GitHub, Jenkins, Docker, Kubernetes, Ansible, Terraform, Prometheus, Grafana, Fluentd+ELK, SonarQube, Trivy, ArgoCD
5. **Screenshots** (checklist - capture each):
   - [ ] Git branches, merge conflict, `git log --graph`
   - [ ] Jenkins pipeline green run + webhook trigger
   - [ ] SonarQube dashboard / quality gate
   - [ ] `docker compose ps`, app in browser
   - [ ] `kubectl get all -n taskmanager`; scale, rollout history, rollback
   - [ ] Ansible playbook output
   - [ ] `terraform plan/apply/output`
   - [ ] Grafana dashboard; Prometheus targets
   - [ ] Kibana log search
   - [ ] Blue/green switch
   - [ ] ArgoCD synced app
6. **Results** - build time, response time, pods scaled, zero-downtime update
7. **Challenges** - (your real issues, e.g. kubeadm networking, Jenkins docker.sock permissions)
8. **Future Scope** - Helm, Slack alerts, multi-cloud, service mesh, AI log analysis
