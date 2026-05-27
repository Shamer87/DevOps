# Helm deployment

Ця папка використовується для гілки `helm-deploy`.

## Що тут є

- `devops-notes/` - власний Helm chart для Python застосунку.
- MongoDB підключена як dependency через публічний chart `bitnami/mongodb`.
- Ручних Kubernetes YAML для MongoDB у цій гілці немає.

## Підготовка minikube

```bash
minikube start
```

Для локальних Docker images у PowerShell:

```powershell
& minikube -p minikube docker-env --shell powershell | Invoke-Expression
docker build -f Dockerfile.api -t devops-notes-api:latest .
docker build -f Dockerfile.worker -t devops-notes-worker:latest .
```

## Підготовка Helm dependency

```bash
helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo update
helm dependency update helm/devops-notes
```

## Встановлення

```bash
helm install devops-lab helm/devops-notes --namespace devops-lab --create-namespace
```

Перевірка:

```bash
kubectl get pods -n devops-lab
kubectl get svc -n devops-lab
kubectl port-forward service/devops-lab-devops-notes 8000:8000 -n devops-lab
```

Після цього:

```text
http://localhost:8000
```

## Helm upgrade

Зміна кількості реплік API:

```bash
helm upgrade devops-lab helm/devops-notes --namespace devops-lab --set replicaCount=3
helm history devops-lab --namespace devops-lab
```

## Helm rollback

Повернення на попередню ревізію:

```bash
helm rollback devops-lab 1 --namespace devops-lab
helm history devops-lab --namespace devops-lab
```

## Видалення

```bash
helm uninstall devops-lab --namespace devops-lab
```
