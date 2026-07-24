# DropboxLite

## Production Ready Cloud File Storage Application on AWS

DropboxLite is a cloud-based file storage application inspired by Dropbox.

Users can securely register, login, upload, download and delete files using a modern web interface.

The application is deployed on AWS EC2 and stores files in Amazon S3 while user information and metadata are stored in MySQL.

---

# Architecture

```
User
   │
   ▼
Nginx
   │
   ▼
Gunicorn
   │
   ▼
Flask Application
   │
   ├────────► Amazon S3
   │
   └────────► MySQL Database
```

---

# Features

- User Registration
- User Login
- Password Hashing
- Session Management
- Upload Files to Amazon S3
- Download Files from Amazon S3
- Delete Files from Amazon S3
- Dashboard
- Admin Panel
- File Search
- Logging
- IAM Role Authentication
- Nginx Reverse Proxy
- Gunicorn WSGI Server

---

# AWS Services Used

- Amazon EC2
- Amazon S3
- IAM Roles
- Security Groups

---

# Tech Stack

Backend

- Python
- Flask

Frontend

- HTML
- CSS
- Bootstrap

Database

- MySQL

Server

- Gunicorn
- Nginx

Cloud

- AWS

Version Control

- Git
- GitHub

---

# Project Workflow

1. User registers.
2. Password is securely hashed.
3. User logs into the application.
4. Flask authenticates the user.
5. User uploads files.
6. File is stored in Amazon S3.
7. Metadata is stored in MySQL.
8. Dashboard displays uploaded files.
9. User can download or delete files.
10. Every activity is logged.

---

# Security Features

- Password Hashing
- IAM Role Authentication
- Secure File Upload
- Session Management
- User Authorization

---

# Future Enhancements

- CloudWatch Monitoring
- SNS Notifications
- Docker
- Kubernetes
- Jenkins CI/CD
- GitHub Actions
- Terraform
- CloudFront
- HTTPS with SSL
- File Sharing Links

---

# Author

Shrutika Parate