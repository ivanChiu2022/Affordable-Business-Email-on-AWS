# Affordable-Business-Email-on-AWS
Afordable Business Email on AWS is a serverless cloud project that enables custom-domain business email addresses without requiring Microsoft 365 or Google Workspace subscriptions.

# Serverless Design

AWS SES
Lambda
S3
Route53


# Description

Affordable Business Email on AWS is a serverless cloud project that enables custom-domain business email addresses without requiring Microsoft 365 or Google Workspace subscriptions.

The solution leverages Amazon SES for inbound and outbound email processing, Amazon S3 for email storage, AWS Lambda for automated forwarding, and Route 53 for DNS management. Incoming emails sent to [admin@email.com] (SES EMAIL) are automatically received, processed, and forwarded to Gmail with minimal operational cost.

This project demonstrates AWS serverless architecture, event-driven automation, IAM security configuration, DNS management, and cost-optimized cloud design.

The architecture is fully serverless and operates with minimal monthly cost.

# Features

Custom business email address
Amazon SES inbound email receiving
Automatic email storage in Amazon S3
AWS Lambda email processing
Automatic forwarding to Gmail
No mailbox licensing costs
Fully managed AWS infrastructure

# Architecture

![Affordable Business Email on AWS](https://github.com/ivanChiu2022/Affordable-Business-Email-on-AWS/blob/main/Affordable%20Business%20Email%20on%20AWS.png?raw=true)

# Amazon SES

Used for:

Receiving inbound email
Sending forwarded email

Setup : 

1) Verified Identities (your Domain & personal email)
2) Receipt Rule Set : Deliver to Amazon S3 Bucket
3) IAM Permissions

        Lambda execution role requires:

        s3
        ses

        Example:

        {
        "Effect": "Allow",
        "Action": [
        "s3",
        "ses"
        ],
        "Resource": "*"
        }

# S3

Storing raw email files received by SES

# AWS Lambda

Used for:

Reading inbound email from S3
Extracting sender , subject, content and html/css files
Forwarding content to personal email

Flow : 

Triggered when new email is stored in S3.
Reads raw email content.
Extracts sender and subject.
Creates forwarded email.
Sends email to Gmail using Amazon SES.

# Route 53

Used for:

DNS management
MX record configuration

DNS Configuration
MX Record : 10 inbound-smtp.{your region}.amazonaws.com
