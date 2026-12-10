# CloudMart
### Highly Available E-Commerce Web Application on AWS

CloudMart is a cloud-hosted e-commerce application built with Python Flask and deployed on Amazon Web Services (AWS).

The project demonstrates the deployment of a web application using a multi-Availability Zone application layer, an Application Load Balancer, an Auto Scaling Group, Amazon EC2, and Amazon RDS.

It combines application development with practical cloud infrastructure configuration, deployment, and availability testing.

---

## 1. Project Overview

CloudMart simulates an online shopping platform where users can browse products, manage shopping carts, and place orders.

The application also provides administrative functionality for managing products, orders, and inventory.

Beyond application development, the project focuses on deploying and operating the application in an AWS environment designed to distribute incoming traffic across multiple application instances.

## 2. Architecture

![CloudMart AWS Architecture](docs/architecture/cloudmart-architecture.png)

### Architecture Components

| Component | Purpose |
|---|---|
| Amazon VPC | Provides the isolated AWS network environment |
| Application Load Balancer | Distributes incoming application traffic |
| Target Group | Routes traffic to registered healthy EC2 instances |
| Auto Scaling Group | Maintains and manages application instance capacity |
| Amazon EC2 | Hosts the application |
| Nginx | Acts as the web server and reverse proxy |
| Flask | Runs the application backend |
| Amazon RDS | Hosts the MySQL database |
| Cloudflare Quick Tunnel | Provides temporary HTTPS access for demonstration |

## 3. AWS Infrastructure

The project is deployed in the **Europe (Stockholm) – `eu-north-1`** AWS region.

### Network Configuration

| Setting | Value |
|---|---|
| VPC CIDR | `10.0.0.0/16` |
| Availability Zone 1 | `eu-north-1a` |
| Availability Zone 2 | `eu-north-1b` |
| ALB subnet mapping 1 | `10.0.1.0/24` |
| ALB subnet mapping 2 | `10.0.2.0/24` |

### Application Layer

The application runs on two registered EC2 instances distributed across two Availability Zones.

| Setting | Configuration |
|---|---|
| EC2 Instance Type | `t3.micro` |
| Web Server | Nginx |
| Backend Framework | Flask |
| Load Balancer | CloudMart-ALB |
| Target Group Port | HTTP : 80 |
| Healthy Registered Targets | 2 |

### Auto Scaling Configuration

The application instances are managed by an Auto Scaling Group named `CloudMart-ASG`.

| Setting | Value |
|---|---:|
| Minimum Capacity | 2 |
| Desired Capacity | 2 |
| Maximum Capacity | 3 |

This configuration maintains the desired application capacity and allows the group to scale up to three instances.

### Database Layer

The application uses Amazon RDS with MySQL.

| Setting | Configuration |
|---|---|
| Database Identifier | `cloudmart-db` |
| Database Engine | MySQL |
| Instance Class | `db.t4g.micro` |
| Deployment | Single-AZ |
| Availability Zone | `eu-north-1a` |

**Availability consideration:** The application layer spans two Availability Zones. However, the database currently uses a Single-AZ deployment. Therefore, the complete architecture is not fully Multi-AZ.

---

## 4. Application Features

### Customer Features
- User registration and authentication.
- Product browsing.
- Shopping cart functionality.
- Order creation and order management.

### Administrative Features
- Administrative dashboard.
- Product management.
- Add and edit products.
- Inventory management.
- Stock updates.
- Order management.

## 5. Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | Flask |
| Authentication | Flask-Login |
| Database ORM | Flask-SQLAlchemy |
| Database | MySQL |
| Database Migrations | Flask-Migrate |
| Web Server | Nginx |
| Cloud Platform | Amazon Web Services |
| Compute | Amazon EC2 |
| Networking | Amazon VPC |
| Load Balancing | Application Load Balancer |
| Scaling | Auto Scaling Group |
| Database Hosting | Amazon RDS |
| Temporary HTTPS Access | Cloudflare Quick Tunnel |

## 6. Request Flow

The application request flow works as follows:

1. A user accesses CloudMart through a web browser or mobile device.
2. The request reaches the Application Load Balancer.
3. The Target Group forwards traffic to a healthy registered EC2 instance.
4. Nginx receives the request and forwards it to the Flask application.
5. Flask processes the request and communicates with the MySQL database when required.
6. The application returns the response to the user.

The Auto Scaling Group manages the application instances independently of the individual application requests.

## 7. Deployment Verification

The deployed environment was tested to verify application accessibility and infrastructure health.

| Verification | Observed Result |
|---|---|
| Application login page | HTTP 200 |
| Load Balancer requests | HTTP 200 |
| Repeated HTTP requests | 10 successful responses |
| Target Group health | 2 Healthy targets |
| EC2 status checks | 3/3 passed |
| Access from desktop | Successful |
| Access from mobile | Successful |

These results represent tests performed during the deployment process.

## 8. HTTPS Demonstration Access

Cloudflare Quick Tunnel was used to provide temporary HTTPS access to the application.

The browser connects to Cloudflare using HTTPS, while the connection from Cloudflare to the AWS Application Load Balancer currently uses HTTP.

The Quick Tunnel is intended for demonstration and testing. It does not provide a permanent production domain or a guaranteed uptime service.

## 9. Availability and Limitations

The project demonstrates application-layer availability through:

- Two EC2 application instances.
- Two Availability Zones.
- An Application Load Balancer.
- Health checks through the Target Group.
- An Auto Scaling Group with a desired capacity of two instances.

Current infrastructure limitations:

- Amazon RDS is deployed in a Single-AZ configuration.
- HTTPS access uses a temporary Cloudflare Quick Tunnel.
- The current deployment is a practical cloud project, not a claim of complete production-grade high availability.

## 10. Future Improvements

Potential improvements include:

- Configure Amazon RDS Multi-AZ.
- Implement a permanent HTTPS configuration with a custom domain.
- Introduce a CI/CD pipeline.
- Expand automated application testing.
- Improve centralized monitoring and alerting.
- Add further security and infrastructure hardening.

## 11. Project Structure

```text
CloudMart-Highly-Available-Web-App/
│
├── application/
│   ├── app.py
│   ├── requirements.txt
│   ├── templates/
│   └── static/
│
├── docs/
│   └── architecture/
│       ├── cloudmart-architecture.png
│       ├── cloudmart-architecture.svg
│       └── cloudmart-architecture.mmd
│
└── README.md
```

## 12. Repository

**GitHub Repository:**

https://github.com/mohammedadham-27/CloudMart-Highly-Available-Web-App

---

**Project:** CloudMart – Highly Available Web Application  
**Cloud Provider:** Amazon Web Services (AWS)  
**Region:** Europe (Stockholm) – `eu-north-1`  
**Status:** Deployed and operational