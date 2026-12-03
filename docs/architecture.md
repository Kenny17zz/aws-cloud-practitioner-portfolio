# Architecture Decision Record

## Overview

This project implements a classic serverless architecture that maps directly to the AWS Cloud Practitioner exam domains.

```
┌─────────────┐
│   Browser   │
└──────┬──────┘
       │ HTTPS
       ▼
┌─────────────────────┐
│    CloudFront       │  ← CDN + TLS termination + caching
└──────┬──────────────┘
       │
       ├──────────────────────────────┐
       │                              │
       ▼                              ▼
┌──────────────┐              ┌──────────────────┐
│  S3 Bucket   │              │   API Gateway    │
│  (Private)   │              │   (REST)         │
└──────────────┘              └────────┬─────────┘
                                       │
                                       ▼
                              ┌──────────────────┐
                              │     Lambda       │
                              │  (Python 3.12)   │
                              └────────┬─────────┘
                                       │
                                       ▼
                              ┌──────────────────┐
                              │    DynamoDB      │
                              │  (On-Demand)     │
                              └──────────────────┘
```

## Key Design Decisions

### 1. Private S3 + CloudFront (Security)
- The S3 bucket is **completely private**.
- Access is only allowed through CloudFront using **Origin Access Control (OAC)**.
- This follows AWS security best practices (never make S3 public for websites).

### 2. On-Demand DynamoDB
- No provisioned capacity → stays within Free Tier easily.
- Perfect for low-traffic portfolio sites.

### 3. Lowest Lambda Memory (128 MB)
- Reduces cost and stays well within Free Tier compute allocation.

### 4. PriceClass_100 for CloudFront
- Uses only the cheapest edge locations (North America, Europe).
- Still provides excellent performance for most users.

### 5. No Custom Domain
- Avoids Route 53 hosted zone charges and ACM certificate management complexity for the first version.
- You can add a custom domain later.

### 6. Infrastructure as Code (AWS SAM)
- Everything is defined in `template.yaml`.
- Easy to deploy, update, and delete (`sam delete`).

## CCP Exam Mapping

| Exam Domain                  | How this project demonstrates it                     |
|-----------------------------|------------------------------------------------------|
| Cloud Concepts              | Serverless, elasticity, pay-as-you-go                |
| Security and Compliance     | IAM least privilege, private S3, HTTPS only          |
| Cloud Technology            | S3, CloudFront, Lambda, API Gateway, DynamoDB        |
| Billing, Pricing & Support  | Free Tier usage, on-demand pricing, cost awareness   |
