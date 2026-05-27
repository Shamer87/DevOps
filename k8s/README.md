# Kubernetes manifests

Ця папка використовується для гілки `kubectl-only`.

## Підготовка minikube

```bash
minikube start
minikube docker-env
```

Для PowerShell виконай команду, яку виведе `minikube docker-env`, зазвичай:

```powershell
& minikube -p minikube docker-env --shell powershell | Invoke-Expression
```

Після цього збери Docker images прямо в Docker daemon minikube:

```bash
docker build -f Dockerfile.api -t devops-notes-api:latest .
docker build -f Dockerfile.worker -t devops-notes-worker:latest .
```

## Розгортання без Helm

```bash
kubectl apply -f k8s/
kubectl get pods -n devops-lab
kubectl get svc -n devops-lab
```

Відкрити API:

```bash
minikube service devops-notes-api -n devops-lab
```

Або через port-forward:

```bash
kubectl port-forward service/devops-notes-api 8000:8000 -n devops-lab
```

Після цього:

```text
http://localhost:8000
```

## Видалення

```bash
kubectl delete -f k8s/
```
