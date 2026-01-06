import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import numpy as np
import time

# Page configuration
st.set_page_config(
    page_title="InReach Activity Monitoring",
    page_icon="MS_logooo.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        padding: 0rem 0rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    h1 {
        color: #1f77b4;
        text-align: center;
        padding: 20px;
    }
    .section-title {
        color: #1f77b4;
        font-size: 20px;
        font-weight: bold;
        margin-top: 20px;
        margin-bottom: 10px;
    }
    </style>
""", unsafe_allow_html=True)

# Load data
@st.cache_data(ttl=86400)  # Cache for 24 hours (86400 seconds)
def load_data():
    file_path = r"C:\Users\Sughnen.Wanshe\OneDrive - MSI Reproductive Choices\MIS Data WareHouse\In-Reach Tracking Report.xlsx"
    try:
        # Load the main data sheet
        df = pd.read_excel(file_path, sheet_name='Data')
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None

df = load_data()

if df is not None:
    # Title
    st.markdown("<h1> InReach Activity Monitoring Report</h1>", unsafe_allow_html=True)
    
    # Refresh Button
    st.write("")
    col1, col2, col3 = st.columns(3)
    with col3:
        if st.button("🔄 Refresh Data", use_container_width=False):
            st.cache_data.clear()
            st.rerun()
    
    st.write("")
    
    # Sidebar filters
    st.sidebar.markdown("### 🔍 Filters")
    
    # Get unique values for filters - using actual column names
    regions = sorted([x for x in df['region'].unique().tolist() if pd.notna(x)]) if 'region' in df.columns else []
    states = sorted([x for x in df['state'].unique().tolist() if pd.notna(x)]) if 'state' in df.columns else []
    channels = sorted([x for x in df['channel'].unique().tolist() if pd.notna(x)]) if 'channel' in df.columns else []
    
    # Extract year and month from date column if available
    if ' ' in df.columns:
        df['year'] = pd.to_datetime(df[' '], errors='coerce').dt.year
        df['month'] = pd.to_datetime(df[' '], errors='coerce').dt.month
        df['month_name'] = pd.to_datetime(df[' '], errors='coerce').dt.strftime('%B')
        years = sorted([x for x in df['year'].unique().tolist() if pd.notna(x)])
        months = sorted([x for x in df['month'].unique().tolist() if pd.notna(x)])
    else:
        years = []
        months = []
    
    # Create filter selections
    selected_region = st.sidebar.multiselect(
        "Select Region",
        options=regions,
        default=regions,
        key="region_filter"
    )
    
    selected_state = st.sidebar.multiselect(
        "Select State",
        options=states,
        default=states,
        key="state_filter"
    )
    
    selected_channel = st.sidebar.multiselect(
        "Select Channel",
        options=channels,
        default=channels,
        key="channel_filter"
    )
    
    if years:
        selected_year = st.sidebar.multiselect(
            "Select Year",
            options=years,
            default=years,
            key="year_filter"
        )
    else:
        selected_year = []
    
    # Apply filters
    filtered_df = df.copy()
    
    if selected_region:
        filtered_df = filtered_df[filtered_df['region'].isin(selected_region)]
    
    if selected_state:
        filtered_df = filtered_df[filtered_df['state'].isin(selected_state)]
    
    if selected_channel:
        filtered_df = filtered_df[filtered_df['channel'].isin(selected_channel)]
    
    if selected_year and years:
        filtered_df = filtered_df[filtered_df['year'].isin(selected_year)]
    
    # Key Metrics Section
    st.markdown('<p class="section-title"> Key Performance Indicators</p>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        # Count of in-reaches from mobilisation data
        total_clients = filtered_df['mobilisation/totalclients'].sum() if 'mobilisation/totalclients' in filtered_df.columns else 0
        st.metric("Total Clients Served", f"{total_clients:,.0f}")
    
    with col2:
        # Total services provided
        total_services = filtered_df['mobilisation/totalservices'].sum() if 'mobilisation/totalservices' in filtered_df.columns else 0
        st.metric("Total Services Provided", f"{total_services:,.0f}")
    
    with col3:
        # Total in-reaches (count of rows)
        total_inreaches = len(filtered_df)
        st.metric("In-Reaches Count", f"{total_inreaches:,.0f}")
    
    with col4:
        # Quality metric - days to submission
        avg_days_submission = filtered_df['quality_days_to_submission'].mean() if 'quality_days_to_submission' in filtered_df.columns else 0
        st.metric("Avg Days to Submit", f"{avg_days_submission:.1f}")
    
    # Charts Section
    st.markdown('<p class="section-title"> Activity Analysis</p>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    # Chart 1: In-Reaches by Region
    with col1:
        if 'region' in filtered_df.columns and len(filtered_df) > 0:
            region_data = filtered_df.groupby('region').size().sort_values(ascending=False)
            if len(region_data) > 0:
                fig1 = px.bar(
                    x=region_data.values,
                    y=region_data.index,
                    orientation='h',
                    title="In-Reaches by Region",
                    labels={'x': 'Number of In-Reaches', 'y': 'Region'},
                    color=region_data.values,
                    color_continuous_scale='Blues'
                )
                fig1.update_layout(height=400, showlegend=False)
                st.plotly_chart(fig1, use_container_width=True)
            else:
                st.warning("No data available for Region chart")
        else:
            st.warning("No data available for Region chart")
    
    # Chart 2: In-Reaches by State
    with col2:
        if 'state' in filtered_df.columns and len(filtered_df) > 0:
            state_data = filtered_df.groupby('state').size().sort_values(ascending=False).head(10)
            if len(state_data) > 0:
                fig2 = px.bar(
                    x=state_data.values,
                    y=state_data.index,
                    orientation='h',
                    title="Top 10 In-Reaches by State",
                    labels={'x': 'Number of In-Reaches', 'y': 'State'},
                    color=state_data.values,
                    color_continuous_scale='Viridis'
                )
                fig2.update_layout(height=400, showlegend=False)
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.warning("No data available for State chart")
        else:
            st.warning("No data available for State chart")
    
    # Chart 3: Services Distribution
    col1, col2 = st.columns(2)
    
    with col1:
        if 'mobilisation/totalclients' in filtered_df.columns and 'mobilisation/totalservices' in filtered_df.columns and len(filtered_df) > 0:
            services_summary = {
                'Clients': filtered_df['mobilisation/totalclients'].sum(),
                'Services': filtered_df['mobilisation/totalservices'].sum()
            }
            fig3 = px.bar(
                x=list(services_summary.keys()),
                y=list(services_summary.values()),
                title="Clients vs Services",
                color=list(services_summary.keys()),
                color_discrete_sequence=['#1f77b4', '#ff7f0e']
            )
            fig3.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.warning("No data available for Services chart")
    
    # Chart 4: Commodity Distribution
    with col2:
        if len(filtered_df) > 0:
            commodity_cols = {
                'Implanon': 'commodity/implanon_count',
                'Jadelle': 'commodity/jadelle_count',
                'IUCD': 'commodity/iucd_count',
                'Levoplant': 'commodity/levoplant_count'
            }
            
            commodity_data = {}
            for name, col in commodity_cols.items():
                if col in filtered_df.columns:
                    commodity_data[name] = filtered_df[col].sum()
            
            if commodity_data and sum(commodity_data.values()) > 0:
                fig4 = px.pie(
                    values=list(commodity_data.values()),
                    names=list(commodity_data.keys()),
                    title="Commodity Distribution"
                )
                fig4.update_layout(height=400)
                st.plotly_chart(fig4, use_container_width=True)
            else:
                st.warning("No commodity data available")
        else:
            st.warning("No data available for Commodity chart")
    
    # Chart 5: Trend Over Time
    st.markdown('<p class="section-title"> Trends Over Time</p>', unsafe_allow_html=True)
    
    if 'yyyymm' in filtered_df.columns:
        time_data = filtered_df.groupby('yyyymm').agg({
            'mobilisation/totalclients': 'sum',
            'mobilisation/totalservices': 'sum'
        }).reset_index()
        time_data = time_data.sort_values('yyyymm')
        
        fig5 = go.Figure()
        fig5.add_trace(go.Scatter(
            x=time_data['yyyymm'],
            y=time_data['mobilisation/totalclients'],
            mode='lines+markers',
            name='Total Clients',
            line=dict(color='#1f77b4')
        ))
        fig5.add_trace(go.Scatter(
            x=time_data['yyyymm'],
            y=time_data['mobilisation/totalservices'],
            mode='lines+markers',
            name='Total Services',
            line=dict(color='#ff7f0e')
        ))
        fig5.update_layout(
            title="Clients and Services Trend",
            xaxis_title="Year-Month",
            yaxis_title="Count",
            height=400,
            hovermode='x unified'
        )
        st.plotly_chart(fig5, use_container_width=True)
    
    # Channel Distribution
    st.markdown('<p class="section-title"> Channel Distribution</p>', unsafe_allow_html=True)
    
    if 'channel' in filtered_df.columns:
        channel_data = filtered_df.groupby('channel').agg({
            'mobilisation/totalclients': 'sum',
            'mobilisation/totalservices': 'sum'
        }).reset_index().sort_values('mobilisation/totalclients', ascending=False)
        
        fig6 = go.Figure()
        fig6.add_trace(go.Bar(
            x=channel_data['channel'],
            y=channel_data['mobilisation/totalclients'],
            name='Clients',
            marker_color='#1f77b4'
        ))
        fig6.add_trace(go.Bar(
            x=channel_data['channel'],
            y=channel_data['mobilisation/totalservices'],
            name='Services',
            marker_color='#ff7f0e'
        ))
        fig6.update_layout(
            title="Clients and Services by Channel",
            barmode='group',
            height=400
        )
        st.plotly_chart(fig6, use_container_width=True)
    
    # Data Table Section
    st.markdown('<p class="section-title"> Detailed Data</p>', unsafe_allow_html=True)
    
    # Select key columns to display
    display_cols = [
        ' ', 'preambles/arrivaltime', 'preambles/assessor', 'preambles/sdp',
        'region', 'state', 'channel', 'mobilisation/totalclients',
        'mobilisation/totalservices', 'quality_days_to_submission'
    ]
    display_cols = [col for col in display_cols if col in filtered_df.columns]
    
    st.dataframe(
        filtered_df[display_cols],
        use_container_width=True,
        height=400
    )
    
    # Download data button
    csv = filtered_df.to_csv(index=False)
    st.download_button(
        label="📥 Download Filtered Data as CSV",
        data=csv,
        file_name=f"inreach_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )

else:
    st.error("Unable to load data. Please check the file path.")