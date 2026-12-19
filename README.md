# Kubernetes Homework - RNZ0A6
*Note: The assignment and all tests were completed independently. AI was only used to format this README.*

## 1. Application overview
Two-tier web application deployed in Kubernetes (`rnz0a6` namespace) consisting of an Nginx reverse proxy frontend, a Python Flask REST API backend (`/api/message`, `/api/info`, `/api/compute`, `/health`), an automated load-generator workload, Horizontal Pod Autoscaler (HPA), and a Helm chart.

## 2. Architecture
Browser -> Nginx Frontend (`NodePort :32345`) -> `python-backend` Service (`ClusterIP :5080`) -> Python Backend Pods (2-5 replicas, HPA).
The `python-load-generator` Pod runs the same image with `APP_MODE=load-generator` and sends requests directly to `http://python-backend:5080`.

## 3. Docker image creation
Built from `python-app/Dockerfile` (`python:3.11-slim`, port `5000`) and pushed to Docker Hub (`duruczkristof/python-homework:1.0` and `2.0`).

## 4. Kubernetes deployment
Deployed with `kubectl apply -f manifests/` into namespace `rnz0a6`. Nginx uses `nginx-config` ConfigMap for `nginx.conf` and `index.html`.

## 5. Load generation
Controlled via `load-generator-config` ConfigMap (`BACKEND_URL`, `REQUEST_INTERVAL`, `COMPUTE_DURATION`, `CONCURRENT_REQUESTS`). Updating the ConfigMap requires `kubectl rollout restart deployment/python-load-generator -n rnz0a6`.

## 6. Resource management
All Deployments define CPU/memory requests and limits (Python: `100m/500m` CPU, `128Mi/256Mi` RAM; Nginx: `50m/250m`, `64Mi/128Mi`; Load-generator: `50m/200m`, `64Mi/128Mi`). Requests guarantee scheduling and allow HPA to calculate utilization percentage; limits throttle CPU or terminate OOM containers.

## 7. HPA
`python-hpa` (`autoscaling/v2`) scales `python-backend` between 2 and 5 replicas at 50% CPU utilization target.

## 8. Fault tolerance
Deleting `nginx-frontend` or `python-backend` Pods triggers immediate recreation by their ReplicaSets (`nginx-frontend-77c7ff656c-gg6wz`, `python-backend-84bd749f55-nctjs`) without downtime.

## 9. Helm
Chart `RNZ0A6HW` (`helm/webapp`) parameterizes all settings in `values.yaml`. Managed via `./deploy.sh` (`helm upgrade --install webapp ./helm/webapp --namespace rnz0a6 --create-namespace`) and `helm uninstall webapp -n rnz0a6`.

## 10. Test results

### Backend endpoints & load balancing (different hostnames)
    {"application":"Kubernetes homework","message":"Hello from Python!","version":"1.0"}
    {"hostname":"python-backend-84bd749f55-d2z28","version":"1.0"}
    {"hostname":"python-backend-84bd749f55-skd6l","version":"1.0"}
    {"calculation":"prime numbers","execution_time":2.0,"hostname":"python-backend-84bd749f55-w7gtz","result":15789}

### High load CPU usage & HPA scale-up (2 -> 5 replicas)
    NAME         REFERENCE                   TARGETS         MINPODS   MAXPODS   REPLICAS   AGE
    python-hpa   Deployment/python-backend   cpu: 314%/50%   2         5         5          16m

    python-backend-84bd749f55-85cjw   173m   27Mi
    python-backend-84bd749f55-d2z28   463m   28Mi
    python-backend-84bd749f55-h8mnt   465m   27Mi
    python-backend-84bd749f55-skd6l   473m   27Mi
    python-backend-84bd749f55-w7gtz   447m   27Mi

### Scale-down (5 -> 2 replicas), Rolling Update (v2.0) & Helm
    python-hpa   Deployment/python-backend   cpu: 2%/50%   2         5         2          24m
    {"application":"Kubernetes homework","message":"Hello from Python v2.0!","version":"1.0"}
    NAME: webapp | NAMESPACE: rnz0a6 | STATUS: deployed | REVISION: 2
