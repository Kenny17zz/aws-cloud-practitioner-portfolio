# Serverless Portfolio on AWS

A personal portfolio site hosted entirely on AWS serverless services, with a live visitor counter. I built and deployed it myself to turn Cloud Practitioner knowledge into hands-on practice.

**Live site:** https://d19kskzf7zmx7z.cloudfront.net

**Certification:** [AWS Certified Cloud Practitioner](https://www.credly.com/badges/2c435ba5-4ef0-44f8-9c71-5b519c9d4170/public_url)
![Screenshot of the deployed site](docs/Screenshot.png)
<!-- Save a screenshot of the live site as docs/Screenshot.png -->

---

## What it does

- Serves a static portfolio page over HTTPS through **CloudFront**
- Keeps the **S3** bucket completely private; only CloudFront can read it (Origin Access Control)
- Counts visitors: the page calls **API Gateway**, which triggers a **Lambda** function that atomically increments a number in **DynamoDB**
- Is defined entirely as code in one **AWS SAM** template, so the whole stack deploys and deletes with one command each
- Emails me through **CloudWatch + SNS** if the Lambda function reports errors

## Architecture

```
Browser
   │  HTTPS
   ▼
CloudFront ──► S3 (private bucket, static files)
   │
   └─ page JS calls ──► API Gateway ──► Lambda (Python 3.14) ──► DynamoDB
                         POST /count      (128 MB)               (on-demand)
                                              │
                                              └──► CloudWatch Logs / Alarm ──► SNS email
```

| Service | Role in this project |
|---|---|
| S3 | Stores the site files; public access fully blocked, encryption at rest |
| CloudFront | HTTPS, caching, security headers, and the only allowed reader of the bucket |
| API Gateway (REST) | Public `POST /count` endpoint, throttled to 5 requests/second (burst 10) |
| Lambda | Increments and returns the visitor count |
| DynamoDB | Stores one counter item, on-demand billing |
| IAM | Lambda role that can only call `UpdateItem` on one table |
| CloudWatch | 14-day log retention and an alarm on Lambda errors |
| SNS | Sends the alarm email |
| AWS SAM / CloudFormation | Infrastructure as code |

More on the reasoning behind each choice: [docs/architecture.md](docs/architecture.md).

## Well-Architected review

How the design maps to the six pillars of the AWS Well-Architected Framework:

- **Operational excellence:** everything is in `infrastructure/template.yaml`, so deployments are repeatable. Logs are retained for 14 days and an alarm flags Lambda errors.
- **Security:** the bucket is private and reachable only through CloudFront with OAC. Viewers are redirected to HTTPS and get AWS's managed security-headers policy. The Lambda role allows only `dynamodb:UpdateItem` on one table. I work through an IAM user with MFA, not the root account.
- **Reliability:** every service is managed and scales on its own. The counter uses DynamoDB's atomic `ADD`, so concurrent visitors don't overwrite each other. (Not covered: backups or multi-region failover.)
- **Performance efficiency:** CloudFront caches the static files at edge locations, and Lambda and DynamoDB scale with demand without capacity planning.
- **Cost optimization:** pay-per-request DynamoDB, 128 MB Lambda, CloudFront `PriceClass_100`, API throttling, and no always-on resources such as EC2, NAT Gateway, or RDS.
- **Sustainability:** nothing runs idle. Compute is used only when someone loads the page.

## Project structure

```
.
├── frontend/                     # index.html, styles.css, script.js
├── backend/visitor_counter/      # app.py (Lambda handler)
├── infrastructure/template.yaml  # SAM template
└── docs/                         # architecture.md, cost-estimate.md
```

## Deploy your own copy

**You need:** an AWS account, an IAM user with CLI access keys (not root), the [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html) configured with `aws configure`, and the [SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html). I used Git Bash on Windows with Python 3.14, so the template uses the `python3.14` Lambda runtime. If you have a different Python version, change `Runtime` in `template.yaml` to match.

**1. Clone and build**

```bash
git clone https://github.com/Kenny17zz/aws-cloud-practitioner-portfolio.git
cd aws-cloud-practitioner-portfolio/infrastructure
sam validate --lint
sam build
```

**2. Deploy**

```bash
sam deploy --guided
```

I used the stack name `cloud-practitioner-portfolio` and the `us-east-1` region. SAM asks for an `AlertEmail`; AWS then emails a confirmation link you must click for alarm notifications to work. Accept the prompt about the function having no authentication, since the counter endpoint is public by design and throttled.

**3. Point the frontend at your API**

Get the outputs, then set the API URL in `frontend/script.js` (change only the `const API_URL` line):

```bash
sam list stack-outputs --stack-name cloud-practitioner-portfolio
```

**4. Upload the site and clear the cache**

```bash
aws s3 sync ../frontend s3://<WebsiteBucketName> --delete
MSYS_NO_PATHCONV=1 aws cloudfront create-invalidation --distribution-id <CloudFrontDistributionId> --paths "/*"
```

(`MSYS_NO_PATHCONV=1` stops Git Bash on Windows from rewriting `/*` into a file path.)

**5. Open `CloudFrontURL`.** The visitor count should show a number.

### Test the API directly

```bash
curl -X POST <ApiUrl>
```

### Tear it down

```bash
aws s3 rm s3://<WebsiteBucketName> --recursive
sam delete
```

## Cost

I designed it to stay close to zero cost at portfolio traffic, and I set up an AWS Budget alert to confirm it. AWS changed free usage for new accounts in 2025, and my account also had promotional credits, so check the current terms on the [AWS Free Tier page](https://aws.amazon.com/free/) for your own account. Details: [docs/cost-estimate.md](docs/cost-estimate.md).

## What I learned

<!-- Rewrite these in your own words. They are seeded from problems that actually came up. -->

- **Region matters.** I assumed one region but my stack deployed to `us-east-1`. When I couldn't find the API in the console, the cause was the region selector. Now I check the region before anything else.
- **Match the runtime to the machine.** `sam build` needs a local Python that matches the template's runtime. I used Python 3.14, which Lambda supports, so I changed the template instead of installing another version.
- **Sed replaces exactly what you tell it to.** When I updated `script.js`, I had to change only the `const API_URL` line, not the placeholder check below it, or the counter would never run.
- **Git Bash rewrites paths.** The CloudFront invalidation path `/*` breaks unless Git Bash is stopped from converting it to a Windows path.
- **Least privilege takes work.** SAM's convenient `DynamoDBCrudPolicy` grants more than my function needs, so I replaced it with a one-action policy.

## Known limitations and next steps

- The counter counts page loads, not unique visitors.
- CORS is open (`*`); it could be restricted to the CloudFront domain.
- No custom domain yet (Route 53 + ACM).
- No CI/CD yet; a GitHub Actions workflow using OIDC would deploy on push.
- DynamoDB point-in-time recovery is off to avoid extra cost.
- Missing pages return the home page (CloudFront maps 403/404 to `index.html`).
