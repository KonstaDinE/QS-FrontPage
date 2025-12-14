# QuickSight Dashboard Viewer

A Streamlit application to display embedded AWS QuickSight dashboards with IAM authentication.

## Features

- ✅ IAM-based authentication for secure embedding
- ✅ Support for anonymous and registered user embedding
- ✅ Automatic signed URL generation
- ✅ Clean, modern UI with sidebar navigation
- ✅ Multiple dashboard support
- ✅ Session management

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure AWS Credentials

Choose one of the following methods:

**Option A: Environment Variables (Recommended)**
```powershell
# PowerShell
$env:AWS_ACCESS_KEY_ID="your-access-key-id"
$env:AWS_SECRET_ACCESS_KEY="your-secret-access-key"
$env:AWS_REGION="us-east-1"
```

**Option B: AWS Credentials File**
Create `~/.aws/credentials` (Windows: `C:\Users\YourUsername\.aws\credentials`):
```ini
[default]
aws_access_key_id = your-access-key-id
aws_secret_access_key = your-secret-access-key
region = us-east-1
```

**Option C: Update config.py**
Edit `config.py` and add your credentials (not recommended for production).

### 3. Configure IAM Permissions

Your IAM user/role needs the following permissions:
- `quicksight:GenerateEmbedUrlForAnonymousUser` (for anonymous embedding)
- `quicksight:GenerateEmbedUrlForRegisteredUser` (for registered user embedding)
- `quicksight:DescribeDashboard`
- `quicksight:GetDashboardEmbedUrl`
- `sts:GetCallerIdentity`

See [IAM_SETUP.md](IAM_SETUP.md) for detailed IAM configuration instructions.

### 4. Configure Dashboard IDs

Edit `config.py` and update the `DASHBOARDS` dictionary with your QuickSight dashboard IDs:

```python
DASHBOARDS = {
    "Raw Material": {
        "dashboard_id": "your-actual-dashboard-id",
        "description": "Raw Material dashboard",
        "user_arn": None,  # None for anonymous, or QuickSight user ARN
        "session_lifetime": 3600  # Session lifetime in seconds
    }
}
```

### 5. Run the Application

```bash
python -m streamlit run app.py
```

Or use the provided scripts:
- **Windows**: Double-click `run_app.bat`
- **PowerShell**: Run `.\run_app.ps1`

The app will open at `http://localhost:8501`

## Getting Dashboard IDs

### From QuickSight Console URL
When viewing a dashboard, the URL contains the dashboard ID:
```
https://region.quicksight.aws.amazon.com/sight/dashboard/DASHBOARD_ID_HERE
```

### Using AWS CLI
```bash
aws quicksight list-dashboards --aws-account-id YOUR_ACCOUNT_ID --region YOUR_REGION
```

## Configuration Files

- **`app.py`**: Main Streamlit application
- **`config.py`**: Configuration for AWS credentials and dashboard IDs
- **`quicksight_auth.py`**: QuickSight authentication helper
- **`IAM_SETUP.md`**: Detailed IAM setup guide

## Troubleshooting

### "Access denied" Error
- Verify IAM policy includes required permissions
- Check that policy is attached to your IAM user/role
- Ensure AWS credentials are correct

### "Dashboard not found" Error
- Verify dashboard ID is correct
- Check dashboard exists in the specified region
- Ensure correct AWS account

### "AWS credentials not found" Error
- Set environment variables (see Step 2)
- Or configure AWS credentials file
- Or update config.py

For more troubleshooting, see [IAM_SETUP.md](IAM_SETUP.md).

## Security Notes

- ⚠️ Never commit credentials to git
- ✅ Use environment variables or AWS credentials file
- ✅ Use IAM roles for production
- ✅ Configure domain allowlist in QuickSight
- ✅ Rotate credentials regularly

## Additional Resources

- [IAM Setup Guide](IAM_SETUP.md) - Detailed IAM configuration
- [AWS QuickSight Embedding Docs](https://docs.aws.amazon.com/quicksight/latest/user/embedded-analytics.html)


