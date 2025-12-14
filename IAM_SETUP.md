# QuickSight IAM Setup Guide

This guide explains how to configure IAM roles and permissions for embedding QuickSight dashboards.

## Prerequisites

- AWS Account with QuickSight access
- QuickSight dashboards created
- AWS CLI or boto3 configured

## Step 1: Configure AWS Credentials

You have three options to provide AWS credentials:

### Option A: Environment Variables (Recommended for Development)

```powershell
# PowerShell
$env:AWS_ACCESS_KEY_ID="your-access-key-id"
$env:AWS_SECRET_ACCESS_KEY="your-secret-access-key"
$env:AWS_REGION="us-east-1"
```

```bash
# Linux/Mac
export AWS_ACCESS_KEY_ID="your-access-key-id"
export AWS_SECRET_ACCESS_KEY="your-secret-access-key"
export AWS_REGION="us-east-1"
```

### Option B: AWS Credentials File

Create/edit `~/.aws/credentials` (Windows: `C:\Users\YourUsername\.aws\credentials`):

```ini
[default]
aws_access_key_id = your-access-key-id
aws_secret_access_key = your-secret-access-key
region = us-east-1
```

### Option C: Update config.py

Edit `config.py` and add your credentials directly (not recommended for production).

## Step 2: Create IAM Policy

Create an IAM policy with the following permissions:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "quicksight:GenerateEmbedUrlForAnonymousUser",
                "quicksight:GenerateEmbedUrlForRegisteredUser",
                "quicksight:DescribeDashboard",
                "quicksight:GetDashboardEmbedUrl",
                "quicksight:ListDashboards"
            ],
            "Resource": "*"
        },
        {
            "Effect": "Allow",
            "Action": [
                "sts:GetCallerIdentity"
            ],
            "Resource": "*"
        }
    ]
}
```

### For Anonymous Embedding (Recommended for Public Dashboards)

If you're using anonymous embedding, you only need:
- `quicksight:GenerateEmbedUrlForAnonymousUser`
- `quicksight:DescribeDashboard`
- `sts:GetCallerIdentity`

### For Registered User Embedding

If embedding for specific QuickSight users, you need:
- `quicksight:GenerateEmbedUrlForRegisteredUser`
- `quicksight:DescribeDashboard`
- `sts:GetCallerIdentity`

## Step 3: Attach Policy to IAM User/Role

### For IAM User:

1. Go to AWS IAM Console → Users
2. Select your user
3. Click "Add permissions" → "Attach policies directly"
4. Create a new policy or attach an existing one with the permissions above

### For IAM Role:

1. Go to AWS IAM Console → Roles
2. Select your role (or create a new one)
3. Click "Add permissions" → "Create inline policy" or "Attach policies"
4. Add the policy from Step 2

## Step 4: Configure QuickSight Dashboard for Embedding

1. Open AWS QuickSight Console
2. Navigate to your dashboard
3. Click "Share" → "Embed dashboard"
4. Choose embedding type:
   - **Anonymous embedding**: For public or unauthenticated access
   - **Registered user embedding**: For authenticated QuickSight users
5. Configure domain allowlist (optional but recommended)
6. Note your dashboard ID (found in the URL or API response)

## Step 5: Update Configuration

1. Open `config.py`
2. Update `AWS_REGION` to match your QuickSight region
3. Update `DASHBOARDS` dictionary with your dashboard IDs:

```python
DASHBOARDS = {
    "Raw Material": {
        "dashboard_id": "your-actual-dashboard-id-here",
        "description": "Raw Material dashboard",
        "user_arn": None,  # None for anonymous, or QuickSight user ARN
        "session_lifetime": 3600
    }
}
```

## Step 6: Get Dashboard IDs

### Method 1: From QuickSight Console URL

When viewing a dashboard, the URL looks like:
```
https://region.quicksight.aws.amazon.com/sight/dashboard/dashboard-id-here
```

The dashboard ID is the last part of the URL.

### Method 2: Using AWS CLI

```bash
aws quicksight list-dashboards --aws-account-id YOUR_ACCOUNT_ID --region YOUR_REGION
```

### Method 3: Using Python/boto3

```python
import boto3
quicksight = boto3.client('quicksight', region_name='us-east-1')
response = quicksight.list_dashboards(AwsAccountId='YOUR_ACCOUNT_ID')
print(response['DashboardSummaryList'])
```

## Step 7: Test the Setup

1. Run the Streamlit app:
   ```powershell
   python -m streamlit run app.py
   ```

2. Check for any error messages
3. If you see authentication errors, verify:
   - AWS credentials are correct
   - IAM policy is attached
   - Dashboard ID is correct
   - Dashboard allows embedding

## Troubleshooting

### Error: "Access denied"

- Verify IAM policy includes all required permissions
- Check that the policy is attached to your IAM user/role
- Ensure you're using the correct AWS credentials

### Error: "Dashboard not found"

- Verify the dashboard ID is correct
- Check that the dashboard exists in the specified region
- Ensure you're using the correct AWS account

### Error: "Failed to generate embed URL"

- Check QuickSight dashboard embedding settings
- Verify domain allowlist if configured
- Ensure embedding is enabled for the dashboard

### Error: "AWS credentials not found"

- Set environment variables (Option A)
- Or configure AWS credentials file (Option B)
- Or update config.py (Option C)

## Security Best Practices

1. **Never commit credentials to git**: Use environment variables or AWS credentials file
2. **Use IAM roles instead of users**: For production, use IAM roles with temporary credentials
3. **Limit permissions**: Only grant the minimum required permissions
4. **Use domain allowlist**: Configure QuickSight to only allow embedding from specific domains
5. **Rotate credentials regularly**: Change access keys periodically
6. **Use session tokens**: For temporary access, use AWS STS session tokens

## Additional Resources

- [AWS QuickSight Embedding Documentation](https://docs.aws.amazon.com/quicksight/latest/user/embedded-analytics.html)
- [IAM Policy Examples](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_examples.html)
- [QuickSight API Reference](https://docs.aws.amazon.com/quicksight/latest/APIReference/Welcome.html)

