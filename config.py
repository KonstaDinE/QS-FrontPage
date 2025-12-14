"""
Configuration file for QuickSight Dashboard Viewer
Set your AWS credentials and dashboard IDs here or use environment variables
"""
import os

# AWS Configuration
AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')  # Change to your QuickSight region
AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID', '')
AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY', '')
AWS_SESSION_TOKEN = os.getenv('AWS_SESSION_TOKEN', '')  # Optional, for temporary credentials

# QuickSight Dashboard Configuration
# Format: "Dashboard Name": {"dashboard_id": "your-dashboard-id", "description": "Dashboard description"}
# For anonymous embedding, leave user_arn as None
# For registered user embedding, provide the QuickSight user ARN
DASHBOARDS = {
    "Raw Material": {
        "dashboard_id": "YOUR_DASHBOARD_ID_1",  # Replace with your actual dashboard ID
        "description": "Raw Material dashboard",
        "user_arn": None,  # None for anonymous, or provide QuickSight user ARN
        "session_lifetime": 3600  # Session lifetime in seconds (1 hour default)
    },
    "Dashboard 2": {
        "dashboard_id": "YOUR_DASHBOARD_ID_2",
        "description": "Sales performance dashboard",
        "user_arn": None,
        "session_lifetime": 3600
    },
    "Dashboard 3": {
        "dashboard_id": "YOUR_DASHBOARD_ID_3",
        "description": "Customer insights dashboard",
        "user_arn": None,
        "session_lifetime": 3600
    }
}

# Embedding mode: 'anonymous' or 'registered_user'
EMBEDDING_MODE = os.getenv('QUICKSIGHT_EMBEDDING_MODE', 'anonymous')

