import streamlit as st
import streamlit.components.v1 as components
import os
import boto3
from quicksight_auth import QuickSightAuth
from config import DASHBOARDS, AWS_REGION, AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_SESSION_TOKEN, EMBEDDING_MODE

# Page configuration
st.set_page_config(
    page_title="QuickSight Dashboards",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .dashboard-container {
        margin-top: 2rem;
    }
    </style>
""", unsafe_allow_html=True)

# Configure AWS credentials if provided
if AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY:
    os.environ['AWS_ACCESS_KEY_ID'] = AWS_ACCESS_KEY_ID
    os.environ['AWS_SECRET_ACCESS_KEY'] = AWS_SECRET_ACCESS_KEY
    if AWS_SESSION_TOKEN:
        os.environ['AWS_SESSION_TOKEN'] = AWS_SESSION_TOKEN
    os.environ['AWS_DEFAULT_REGION'] = AWS_REGION

# Initialize QuickSight authentication
@st.cache_resource
def get_quicksight_auth():
    """Initialize and cache QuickSight auth client"""
    try:
        return QuickSightAuth(aws_region=AWS_REGION)
    except Exception as e:
        st.error(f"Failed to initialize AWS client: {str(e)}")
        st.info("""
        **AWS Credentials Setup:**
        1. Set environment variables: AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY
        2. Or configure AWS credentials file: ~/.aws/credentials
        3. Or update config.py with your credentials
        """)
        return None

# Header
st.markdown('<h1 class="main-header">📊 QuickSight Dashboards</h1>', unsafe_allow_html=True)

# Sidebar for dashboard selection
st.sidebar.title("Dashboard Selection")
st.sidebar.markdown("---")

# Dashboard selection in sidebar
selected_dashboard = st.sidebar.selectbox(
    "Select a Dashboard",
    options=list(DASHBOARDS.keys()),
    index=0
)

# Display selected dashboard info
if selected_dashboard:
    dashboard_info = DASHBOARDS[selected_dashboard]
    st.sidebar.markdown("---")
    st.sidebar.markdown(f"**Description:** {dashboard_info['description']}")
    
    # Check if dashboard ID is configured
    if dashboard_info['dashboard_id'].startswith("YOUR_DASHBOARD_ID"):
        st.warning("⚠️ Please configure your QuickSight dashboard IDs in `config.py`")
        st.info("""
        **How to configure:**
        1. Open `config.py`
        2. Replace `YOUR_DASHBOARD_ID_X` with your actual QuickSight dashboard IDs
        3. You can find dashboard IDs in the QuickSight console URL or API
        """)
    else:
        # Initialize QuickSight auth
        qs_auth = get_quicksight_auth()
        
        if qs_auth is None:
            st.error("Cannot load dashboard. Please check AWS credentials configuration.")
        else:
            try:
                # Generate embed URL
                with st.spinner("Generating dashboard URL..."):
                    if EMBEDDING_MODE == 'anonymous' or dashboard_info.get('user_arn') is None:
                        embed_response = qs_auth.generate_dashboard_embed_url(
                            dashboard_id=dashboard_info['dashboard_id'],
                            session_lifetime=dashboard_info.get('session_lifetime', 3600)
                        )
                    else:
                        embed_response = qs_auth.generate_dashboard_embed_url_for_registered_user(
                            dashboard_id=dashboard_info['dashboard_id'],
                            user_arn=dashboard_info['user_arn'],
                            session_lifetime=dashboard_info.get('session_lifetime', 3600)
                        )
                    
                    embed_url = embed_response['EmbedUrl']
                
                # Display the embedded dashboard
                st.markdown(f"### {selected_dashboard}")
                st.markdown(f"*{dashboard_info['description']}*")
                
                # Embed the QuickSight dashboard using iframe
                dashboard_html = f"""
                <iframe
                    src="{embed_url}"
                    width="100%"
                    height="800"
                    frameborder="0"
                    allowfullscreen
                    style="border: 1px solid #ddd; border-radius: 5px;"
                ></iframe>
                """
                
                components.html(dashboard_html, height=820, scrolling=True)
                
            except Exception as e:
                st.error(f"❌ Error loading dashboard: {str(e)}")
                st.info("""
                **Troubleshooting:**
                1. Verify your AWS credentials are correct
                2. Ensure your IAM role/user has QuickSight permissions
                3. Check that the dashboard ID is correct
                4. Verify the dashboard allows embedding
                5. See IAM_SETUP.md for detailed setup instructions
                """)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666; padding: 20px;'>"
    "Powered by Streamlit & AWS QuickSight"
    "</div>",
    unsafe_allow_html=True
)


