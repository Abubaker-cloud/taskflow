# TaskFlow – End-to-End Cloud & DevOps Project

TaskFlow is a containerized Flask REST API deployed on Kubernetes, with AWS infrastructure provisioning, CI/CD automation, container image management, and application monitoring.

The project demonstrates an end-to-end DevOps workflow, covering application development, infrastructure as code, containerization, continuous integration, container registries, Kubernetes orchestration, Helm deployments, and observability.

## Architecture

```text
                   Developer
                       |
                       v
                  GitHub Repo
                       |
             +---------+---------+
             |                   |
             v                   v
        GitHub Actions      GitHub Actions
          CI Pipeline         AWS ECR Workflow
             |                   |
       Run Pytest Tests       GitHub OIDC
             |                   |
       Build Docker Image   Assume IAM Role
             |                   |
       Publish to GHCR       Amazon ECR
                                 |
                                 v
                           Docker Image
                                 |
                         Manual Image Load
                                 |
                                 v
                         KIND Kubernetes
                                 |
                          Helm Deployment
                                 |
                    +------------+------------+
                    |                         |
                    v                         v
              TaskFlow Pod 1             TaskFlow Pod 2
                    |                         |
                    +------------+------------+
                                 |
                          Kubernetes Service
                                 |
                                 v
                           Flask REST API
                                 |
                                 v
                             PostgreSQL

                    Observability
                    -------------
                    Prometheus
                         |
                         v
                      Grafana
```

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, Flask |
| Database | PostgreSQL |
| Containerization | Docker, Docker Compose |
| Infrastructure as Code | Terraform |
| Cloud Provider | AWS |
| Container Registry | Amazon ECR, GHCR |
| CI/CD | GitHub Actions |
| Authentication | GitHub OIDC, AWS IAM |
| Orchestration | Kubernetes (KIND) |
| Package Management | Helm |
| Monitoring | Prometheus |
| Visualization | Grafana |
| Testing | Pytest |
| Version Control | Git, GitHub |

## Application Features

- RESTful API built with Flask.
- PostgreSQL database integration.
- Create, read, update, and delete tasks.
- Task priority management.
- Application health endpoint.
- Prometheus metrics endpoint.
- Pod hostname exposed through the health endpoint for deployment verification.

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/health` | Application health check |
| GET | `/metrics` | Prometheus metrics |
| GET | `/api/tasks` | Retrieve all tasks |
| GET | `/api/tasks/<id>` | Retrieve a specific task |
| POST | `/api/tasks` | Create a task |
| PUT | `/api/tasks/<id>` | Update a task |
| DELETE | `/api/tasks/<id>` | Delete a task |

## AWS Infrastructure

AWS infrastructure is provisioned using Terraform.

### Resources

- VPC with CIDR `10.0.0.0/16`.
- Two public subnets across different Availability Zones.
- Internet Gateway.
- Public Route Table.
- Route Table Associations.
- Amazon ECR Repository.
- GitHub OIDC Identity Provider.
- IAM Role and ECR permissions for GitHub Actions.

### Amazon ECR

The project uses Amazon Elastic Container Registry to store Docker images.

Image repository:

`taskflow-dev`

Image scanning on push is enabled, and repository encryption uses AES256.

### GitHub OIDC Integration

GitHub Actions authenticates with AWS using OpenID Connect.

This avoids storing long-lived AWS access keys in GitHub repository secrets.

The IAM role is restricted to the configured GitHub repository and main branch.

## CI/CD Pipeline

The project contains two GitHub Actions workflows.

### 1. CI Workflow

File: `.github/workflows/ci.yml`

Triggered by:
- Pushes to `main`.
- Pushes to `feature/**` branches.
- Pull requests targeting `main`.

Pipeline stages:

1. Checkout repository.
2. Set up Python 3.12.
3. Install dependencies.
4. Execute Pytest.
5. Build Docker image.

On successful pushes to `main`, the publish job builds and pushes images to GitHub Container Registry.

### 2. AWS ECR Workflow

File: `.github/workflows/aws-ecr.yml`

Triggered by pushes to `main`.

Pipeline stages:

1. Checkout repository.
2. Authenticate to AWS using GitHub OIDC.
3. Login to Amazon ECR.
4. Build Docker image.
5. Tag the image with the Git commit SHA.
6. Push the image to Amazon ECR.
7. Push the `latest` tag.

## Kubernetes Deployment

The application is deployed on a local multi-node Kubernetes cluster using KIND.

### Cluster Configuration

The cluster contains:

- One control-plane node.
- Two worker nodes.

### Application Deployment

Helm manages the TaskFlow application deployment.

Configuration includes:

- Two application replicas.
- Kubernetes ClusterIP Service.
- PostgreSQL integration.
- Kubernetes health probes.
- CPU and memory requests and limits.
- Configurable image repository and tag.

### Container Image

The currently verified deployment uses:

`464097497854.dkr.ecr.us-east-1.amazonaws.com/taskflow-dev:health-v2`

The image is loaded into KIND nodes before the Helm deployment is upgraded.

### Reliability Tests

The project includes practical tests for Kubernetes reliability:

- Two application replicas running on separate worker nodes.
- Pod self-healing after deleting an application Pod.
- Kubernetes Service routing requests to both application replicas.
- Health endpoint verification.

A test with 20 HTTP requests confirmed that both application Pods received requests.

## Database Persistence

PostgreSQL runs inside Kubernetes.

The database uses:

- PostgreSQL Deployment.
- ClusterIP Service.
- PersistentVolumeClaim.
- Kubernetes Secrets for database credentials.

The PostgreSQL PersistentVolumeClaim is retained to preserve database data.

## Monitoring and Observability

Prometheus and Grafana are deployed using Helm.

### Prometheus

Prometheus collects application metrics from:

`taskflow-helm.taskflow.svc.cluster.local:5000/metrics`

Scrape interval: 15 seconds.

### Grafana

Grafana uses Prometheus as its data source.

The TaskFlow Kubernetes Monitoring dashboard includes:

1. TaskFlow Application Status.
2. HTTP Requests per Second.
3. HTTP Status Codes.
4. Average HTTP Response Time.
5. TaskFlow Pods CPU Usage.
6. TaskFlow Pods Memory Usage.

Grafana persistence is configured using a 2Gi PersistentVolumeClaim.

## Testing Results

The Flask application test suite contains 13 tests.

Latest test execution:

```text
13 passed in 1.86s
```

Additional verification:

| Test | Result |
|---|---|
| Application health check | Passed |
| CRUD operations | Passed |
| Input validation | Passed |
| Docker image build | Passed |
| ECR image push | Passed |
| Helm lint | Passed |
| Helm deployment | Passed |
| Kubernetes rollout | Passed |
| Pod self-healing | Passed |
| Service load balancing | Passed |
| Prometheus scraping | Passed |
| Grafana dashboard | Passed |

## Project Structure

```text
taskflow/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── aws-ecr.yml
│
├── app/
│   ├── routes.py
│   └── models.py
│
├── tests/
│
├── k8s/
│   ├── app/
│   └── postgres/
│
├── taskflow/
│   ├── templates/
│   ├── Chart.yaml
│   └── values.yaml
│
├── monitoring/
│   ├── prometheus/
│   └── grafana/
│
├── terraform/
│   └── environments/
│       └── dev/
│
├── migrations/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Running Locally

Clone the repository:

```bash
git clone https://github.com/Abubaker-cloud/taskflow.git
cd taskflow
```

Create a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run tests:

```bash
pytest -v
```

Build the Docker image:

```bash
docker build -t taskflow:latest .
```

For local multi-container deployment:

```bash
docker compose up -d --build
```

## Deployment Notes

- Kubernetes deployment currently uses KIND, not Amazon EKS.
- The AWS infrastructure and ECR image publishing are automated through Terraform and GitHub Actions.
- Loading the ECR image into KIND and upgrading Helm are currently manual steps.
- AWS resources may incur charges.
- Kubernetes credentials and application secrets must not be committed to Git.

## Future Improvements

Potential future improvements include:

- Automated deployment to Kubernetes.
- Deployment to Amazon EKS.
- GitOps implementation.
- Advanced security scanning.
- Centralized logging.
- Production-grade ingress and TLS configuration.

## Author

**Abubaker Abdallh**

B.Tech Information Technology
Cloud & DevOps Engineering

GitHub: https://github.com/Abubaker-cloud