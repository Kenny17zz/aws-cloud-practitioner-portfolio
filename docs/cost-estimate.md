# Cost Estimate & Free Tier Safety

This project is intentionally designed to stay **inside the AWS Free Tier** under normal personal use.

## Free Tier Coverage (as of 2026)

| Service            | Free Tier Allowance                          | Expected Usage (Portfolio) | Risk of Charges |
|--------------------|----------------------------------------------|----------------------------|-----------------|
| Amazon S3          | 5 GB storage + 20k GET + 2k PUT              | < 50 MB + few thousand requests | Very Low        |
| Amazon CloudFront  | 1 TB data transfer + 10 million requests     | Extremely generous         | Negligible      |
| AWS Lambda         | 1 million requests + 400,000 GB-seconds      | < 10,000 requests          | None            |
| API Gateway        | 1 million API calls                          | < 10,000 calls             | None            |
| DynamoDB           | 25 GB storage + on-demand units              | 1 item only                | None            |
| CloudWatch Logs    | 5 GB ingestion                               | Minimal                    | None            |
| IAM                | Always free                                  | -                          | None            |

## Design Choices That Keep Cost at $0

1. **DynamoDB BillingMode: PAY_PER_REQUEST**  
   No provisioned capacity = no monthly minimum.

2. **Lambda MemorySize: 128**  
   Lowest possible memory setting.

3. **CloudFront PriceClass_100**  
   Uses only the cheapest edge locations.

4. **No Route 53 / Custom Domain**  
   Avoids the $0.50/month hosted zone fee.

5. **No NAT Gateway, EC2, RDS, or Elastic IP**  
   These are the services that commonly generate unexpected bills.

## Recommended Safety Practices

- Set up an **AWS Budget** alert for $1 or $5.
- Enable **Cost Explorer** and check it once a week while learning.
- When you are done documenting the project, run:

```bash
sam delete
```

This removes almost everything and stops any future charges.

## Realistic Monthly Cost

Under normal personal portfolio traffic (even a few hundred visitors):

**Expected cost: $0.00**
