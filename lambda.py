```python
# Import AWS SDK (boto3) for Python
# Allows Lambda to talk to AWS services such as S3 and SES
import boto3

# Import Python email libraries
# These help us read and create email messages
import email
from email import policy
from email.message import EmailMessage


# Create a connection to Amazon S3
# S3 stores the incoming email files
s3 = boto3.client("s3")

# Create a connection to Amazon SES
# SES is used to send the forwarded email
ses = boto3.client("ses", region_name="us-east-1")


# Email address that will receive forwarded emails
FORWARD_TO = "Your personal Email"

# Email address that appears as the sender
FORWARD_FROM = "the EMAIL you setup in SES"


def lambda_handler(event, context):
    """
    This function runs automatically whenever
    a new email file is created inside the S3 bucket.
    """

    # Get information about the newly uploaded file
    record = event["Records"][0]

    # Bucket name where the email was stored
    bucket = record["s3"]["bucket"]["name"]

    # File path of the email inside the bucket
    key = record["s3"]["object"]["key"]

    print(f"Processing email file: {key}")

    # Download the email file from S3
    obj = s3.get_object(Bucket=bucket, Key=key)

    # Read the file contents as raw bytes
    raw_email = obj["Body"].read()

    # Convert the raw email into a structured email object
    # This allows us to read the sender, subject, body, etc.
    original = email.message_from_bytes(
        raw_email,
        policy=policy.default
    )

    # Extract basic email information
    subject = original.get("Subject", "No Subject")
    original_from = original.get("From", "Unknown Sender")

    print(f"From: {original_from}")
    print(f"Subject: {subject}")

    # Variables to store email content
    text_body = ""
    html_body = ""

    # Some emails contain multiple sections:
    #
    # text/plain  -> normal text version
    # text/html   -> rich formatted version
    #
    # We try to extract both versions.
    if original.is_multipart():

        for part in original.walk():

            content_type = part.get_content_type()

            # Save plain text version
            if content_type == "text/plain" and not text_body:
                text_body = part.get_content()

            # Save HTML version
            elif content_type == "text/html" and not html_body:
                html_body = part.get_content()

    else:

        # Email contains only one section

        if original.get_content_type() == "text/plain":
            text_body = original.get_content()

        elif original.get_content_type() == "text/html":
            html_body = original.get_content()

    # Create a brand-new email that will be sent to Gmail
    msg = EmailMessage()

    msg["From"] = FORWARD_FROM
    msg["To"] = FORWARD_TO

    # Keep the original subject line
    msg["Subject"] = f"FWD: {subject}"

    # Allow Gmail replies to go back to the original sender
    msg["Reply-To"] = original_from

    # Add plain text version
    if text_body:

        msg.set_content(
            f"""
Forwarded Email

Original Sender:
{original_from}

--------------------------------------------------

{text_body}
"""
        )

    else:

        msg.set_content(
            f"""
Forwarded Email

Original Sender:
{original_from}

This email contains HTML content.
"""
        )

    # Add HTML version if available
    # This allows Gmail to display the email nicely
    # instead of showing HTML source code
    if html_body:

        msg.add_alternative(
            f"""
            <html>
              <body>

                <p>
                  <strong>Forwarded from:</strong>
                  {original_from}
                </p>

                <hr>

                {html_body}

              </body>
            </html>
            """,
            subtype="html"
        )

    # Send the email through Amazon SES
    ses.send_raw_email(
        Source=FORWARD_FROM,
        Destinations=[FORWARD_TO],
        RawMessage={
            "Data": msg.as_bytes()
        }
    )

    print("Email forwarded successfully")

    return {
        "statusCode": 200,
        "message": "HTML email forwarded successfully"
    }
```
