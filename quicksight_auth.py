"""
QuickSight Authentication Helper
Handles IAM-based authentication for embedding QuickSight dashboards
"""
import boto3
from botocore.exceptions import ClientError
from datetime import datetime, timedelta
import json


class QuickSightAuth:
    def __init__(self, aws_region='us-east-1'):
        """
        Initialize QuickSight authentication client
        
        Args:
            aws_region: AWS region where QuickSight is hosted
        """
        self.region = aws_region
        self.quicksight_client = boto3.client('quicksight', region_name=aws_region)
        self.sts_client = boto3.client('sts')
    
    def get_account_id(self):
        """Get the AWS account ID"""
        try:
            identity = self.sts_client.get_caller_identity()
            return identity['Account']
        except ClientError as e:
            raise Exception(f"Failed to get AWS account ID: {str(e)}")
    
    def get_user_arn(self):
        """Get the current user/role ARN"""
        try:
            identity = self.sts_client.get_caller_identity()
            return identity['Arn']
        except ClientError as e:
            raise Exception(f"Failed to get user ARN: {str(e)}")
    
    def generate_dashboard_embed_url(self, dashboard_id, user_arn=None, session_lifetime=3600):
        """
        Generate an embedding URL for a QuickSight dashboard
        
        Args:
            dashboard_id: The QuickSight dashboard ID
            user_arn: The ARN of the user/role to embed for (optional, uses current identity if not provided)
            session_lifetime: Session lifetime in seconds (default: 1 hour)
        
        Returns:
            Dictionary with 'EmbedUrl' and 'Status' or raises exception
        """
        account_id = self.get_account_id()
        
        if user_arn is None:
            user_arn = self.get_user_arn()
        
        try:
            response = self.quicksight_client.generate_embed_url_for_anonymous_user(
                AwsAccountId=account_id,
                Namespace='default',  # Change if using a custom namespace
                SessionLifetimeInMinutes=session_lifetime // 60,
                AuthorizedResourceArns=[
                    f"arn:aws:quicksight:{self.region}:{account_id}:dashboard/{dashboard_id}"
                ],
                ExperienceConfiguration={
                    'Dashboard': {
                        'InitialDashboardId': dashboard_id
                    }
                }
            )
            
            return {
                'EmbedUrl': response['EmbedUrl'],
                'Status': response['Status']['StatusCode']
            }
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'AccessDeniedException':
                raise Exception(
                    f"Access denied. Ensure your IAM role/user has the following permissions:\n"
                    f"- quicksight:GenerateEmbedUrlForAnonymousUser\n"
                    f"- quicksight:DescribeDashboard\n"
                    f"- quicksight:GetDashboardEmbedUrl\n"
                    f"Also ensure the dashboard allows anonymous embedding."
                )
            elif error_code == 'ResourceNotFoundException':
                raise Exception(f"Dashboard '{dashboard_id}' not found in account {account_id}")
            else:
                raise Exception(f"Failed to generate embed URL: {str(e)}")
    
    def generate_dashboard_embed_url_for_registered_user(self, dashboard_id, user_arn, session_lifetime=3600):
        """
        Generate an embedding URL for a registered QuickSight user
        
        Args:
            dashboard_id: The QuickSight dashboard ID
            user_arn: The ARN of the registered QuickSight user
            session_lifetime: Session lifetime in seconds (default: 1 hour)
        
        Returns:
            Dictionary with 'EmbedUrl' and 'Status' or raises exception
        """
        account_id = self.get_account_id()
        
        try:
            response = self.quicksight_client.generate_embed_url_for_registered_user(
                AwsAccountId=account_id,
                DashboardId=dashboard_id,
                UserArn=user_arn,
                SessionLifetimeInMinutes=session_lifetime // 60
            )
            
            return {
                'EmbedUrl': response['EmbedUrl'],
                'Status': response['Status']['StatusCode']
            }
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'AccessDeniedException':
                raise Exception(
                    f"Access denied. Ensure your IAM role/user has the following permissions:\n"
                    f"- quicksight:GenerateEmbedUrlForRegisteredUser\n"
                    f"- quicksight:DescribeDashboard\n"
                    f"- quicksight:GetDashboardEmbedUrl"
                )
            elif error_code == 'ResourceNotFoundException':
                raise Exception(f"Dashboard '{dashboard_id}' or user '{user_arn}' not found")
            else:
                raise Exception(f"Failed to generate embed URL: {str(e)}")

