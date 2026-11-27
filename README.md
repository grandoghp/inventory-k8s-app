# Sistema de Inventario en Kubernetes (FastAPI + Jinja2 + PostgreSQL 16)

Proyecto final universitario de Kubernetes diseñado con **Clean Architecture**, principios **SOLID**, configuración **12-factor** y dimensionado específicamente para ejecutarse dentro de una **VM Ubuntu en VMware** (4 vCPU, 8 GB RAM) usando **Minikube (driver `docker`)**.

---

## Arquitectura del Sistema

```text
Actor (Navegador / load-test.py)
   │
   ├──► Ingress (inventory.local / ingress-nginx)
   │         │
   └──► Service LoadBalancer (minikube tunnel)
             │
             ▼
     Deployment: inventory-app (2..5 réplicas, RollingUpdate, non-root)
       ├── HPA (autoscaling/v2 por Memoria @ 75% via metrics-server)
       ├── initContainer: python -m app.infrastructure.persistence.init_db
       └── UI Jinja2 (/) + API REST (/api/v1/products) + /health/{live,ready}
             │
             ▼ (TCP 5432 interno — Service ClusterIP)
     StatefulSet: postgres (1 réplica, PostgreSQL 16-alpine)
       └── volumeClaimTemplates (PVC 1Gi persistente)
```

---

## Mapeo de Principios SOLID

| Principio | Implementación | Archivo |
|---|---|---|
| **S — Single Responsibility** | Entidad de producto con invariantes aisladas y casos de uso dedicados. | `app/domain/entities/product.py`, `app/application/use_cases/product_use_cases.py` |
| **O — Open/Closed** | Nuevos motores de persistencia implementan los puertos sin tocar los casos de uso. | `app/domain/ports/product_repository.py` |
| **L — Liskov Substitution** | `PostgresProductRepository` e `InMemoryProductRepository` son 100% intercambiables. | `app/infrastructure/persistence/postgres_product_repository.py`, `app/infrastructure/persistence/in_memory_product_repository.py` |
| **I — Interface Segregation** | Puertos pequeños y separados (`ProductReader`, `ProductWriter`, `DatabaseHealthChecker`). | `app/domain/ports/product_repository.py` |
| **D — Dependency Inversion** | Casos de uso dependen solo de protocolos; el ensamblaje ocurre en un único *Composition Root*. | `app/config/container.py` |

---

## Mapeo de Manifiestos Kubernetes (`/k8s`)

| Recurso | Archivo | Propósito |
|---|---|---|
| Namespace | `k8s/00-namespace.yaml` | Aísla los recursos en `inventory-app` |
| ConfigMap | `k8s/01-configmap.yaml` | Variables no sensibles (`DB_HOST`, `ENABLE_STRESS`) |
| Secret | `k8s/02-secret.yaml` | Credenciales de ejemplo de PostgreSQL |
| Services DB | `k8s/03-db-service.yaml` | `Headless` (StatefulSet) + `ClusterIP` interno |
| StatefulSet DB | `k8s/04-db-statefulset.yaml` | PostgreSQL 16 + `volumeClaimTemplates` (`1Gi`) |
| Deployment App | `k8s/05-app-deployment.yaml` | 2 réplicas base, `RollingUpdate`, `initContainer`, probes, non-root |
| Service App | `k8s/06-app-service.yaml` | `LoadBalancer` (puerto 80 → 8000) |
| Ingress | `k8s/07-ingress.yaml` | Host `inventory.local` vía `ingress-nginx` |
| HPA | `k8s/08-hpa.yaml` | Autoescalado 2–5 réplicas por **Memoria** (`averageUtilization: 75`) |
| PDB | `k8s/09-pdb.yaml` | Garantiza mínimo 1 pod disponible |
| NetworkPolicy | `k8s/10-networkpolicy.yaml` | Restringe BD a pods de la app (requiere `--cni=calico` para enforcement) |

---

## Despliegue Rápido en Ubuntu + Minikube (Copiar y Pegar)

### 1. Verificar addons necesarios
```bash
minikube addons enable metrics-server
minikube addons enable ingress
```

### 2. Construir imagen y cargarla en Minikube
```bash
docker build -t inventory-app:1.0.0 .
minikube image load inventory-app:1.0.0
```

### 3. Validar y desplegar manifiestos
```bash
kubectl apply --dry-run=client -k k8s/
kubectl apply -k k8s/
kubectl get pods,svc,ingress,hpa,pvc -n inventory-app
```

### 4. Configurar acceso local y probar
```bash
echo "$(minikube ip) inventory.local" | sudo tee -a /etc/hosts
```
Abre `http://inventory.local` en el navegador de Ubuntu (o ejecuta `minikube tunnel` en otra terminal para probar también el `LoadBalancer`).

### 5. Ejecutar tests localmente
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest -v
```
