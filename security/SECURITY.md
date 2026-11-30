# Security Controls Implemented
| Control | Where |
|---|---|
| Static analysis + quality gate | `sonar-project.properties`, Jenkins stages "SonarQube Analysis"/"Quality Gate" |
| Secret management | K8s `Secret` (`k8s/secret.yaml`), Ansible Vault (`ansible/group_vars/vault.yml.example`), `.env` git-ignored |
| Secure Docker image | multi-stage build, slim base, non-root user, healthcheck, `.dockerignore`, Trivy scan in Jenkins |
| RBAC | `k8s/rbac.yaml` (ServiceAccount, Role, RoleBinding, view for group) |
| Jenkins credentials | `credentials('dockerhub-creds')`, `credentials('sonar-token')`, `withCredentials` for Git |
| Pod hardening | `runAsNonRoot`, `allowPrivilegeEscalation: false`, resource limits |
| Passwords | hashed with Werkzeug (PBKDF2) |
