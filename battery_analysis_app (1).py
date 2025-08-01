import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import random
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Battery Cell Data Analysis",
    page_icon="🔋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .section-header {
        font-size: 1.5rem;
        color: #ff7f0e;
        margin-top: 2rem;
        margin-bottom: 1rem;
        border-bottom: 2px solid #ff7f0e;
        padding-bottom: 0.5rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
</style>
""", unsafe_allow_html=True)

# Main header
st.markdown('<h1 class="main-header">🔋 Battery Cell Data Analysis</h1>', unsafe_allow_html=True)

# Initialize session state
if 'cells_data' not in st.session_state:
    st.session_state.cells_data = {}
if 'data_collected' not in st.session_state:
    st.session_state.data_collected = False
if 'current_cell' not in st.session_state:
    st.session_state.current_cell = 0

# Sidebar for data collection
with st.sidebar:
    st.markdown("## 📊 Data Collection")
    
    # Reset button
    if st.button("🔄 Reset All Data", type="secondary"):
        st.session_state.cells_data = {}
        st.session_state.data_collected = False
        st.session_state.current_cell = 0
        st.rerun()
    
    st.markdown("---")
    
    # Data collection section
    if not st.session_state.data_collected:
        st.markdown(f"### Cell {st.session_state.current_cell + 1} of 8")
        
        # Cell type selection
        cell_type = st.selectbox(
            "Select Cell Type:",
            ["lfp", "mnc"],
            key=f"cell_type_{st.session_state.current_cell}"
        )
        
        # Current input
        current = st.number_input(
            "Enter Current (A):",
            min_value=0.1,
            max_value=100.0,
            value=1.0,
            step=0.1,
            key=f"current_{st.session_state.current_cell}"
        )
        
        # Add cell button
        if st.button("➕ Add Cell", type="primary"):
            # Calculate cell parameters
            voltage = 3.2 if cell_type == "lfp" else 3.6
            max_vol = 3.4 if cell_type == "mnc" else 4.0
            min_vol = 2.8 if cell_type == "lfp" else 3.2
            temp = round(random.uniform(25, 40), 1)
            capacity = round(voltage * current, 2)
            
            # Store cell data
            cell_key = f"cell_{st.session_state.current_cell + 1}_{cell_type}"
            st.session_state.cells_data[cell_key] = {
                "Cell ID": cell_key,
                "Cell Type": cell_type,
                "Voltage (V)": voltage,
                "Current (A)": current,
                "Temperature (°C)": temp,
                "Capacity (Ah)": capacity,
                "Max Voltage (V)": max_vol,
                "Min Voltage (V)": min_vol
            }
            
            st.session_state.current_cell += 1
            
            if st.session_state.current_cell >= 8:
                st.session_state.data_collected = True
                st.success("✅ All 8 cells collected!")
            else:
                st.success(f"✅ Cell {st.session_state.current_cell} added!")
            
            st.rerun()
    
    else:
        st.success("✅ Data Collection Complete!")
        st.markdown(f"**Total Cells:** {len(st.session_state.cells_data)}")

# Main content area
if len(st.session_state.cells_data) > 0:
    # Convert to DataFrame
    df = pd.DataFrame.from_dict(st.session_state.cells_data, orient='index')
    
    # Display current progress
    progress = len(st.session_state.cells_data) / 8
    st.progress(progress, text=f"Data Collection Progress: {len(st.session_state.cells_data)}/8 cells")
    
    # Data overview section
    st.markdown('<div class="section-header">📋 Data Overview</div>', unsafe_allow_html=True)
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_capacity = df['Capacity (Ah)'].mean()
        st.metric("Average Capacity", f"{avg_capacity:.2f} Ah")
    
    with col2:
        avg_temp = df['Temperature (°C)'].mean()
        st.metric("Average Temperature", f"{avg_temp:.1f} °C")
    
    with col3:
        lfp_count = len(df[df['Cell Type'] == 'lfp'])
        st.metric("LFP Cells", lfp_count)
    
    with col4:
        mnc_count = len(df[df['Cell Type'] == 'mnc'])
        st.metric("MNC Cells", mnc_count)
    
    # Interactive data table
    st.markdown('<div class="section-header">📊 Interactive Data Table</div>', unsafe_allow_html=True)
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Cell ID": st.column_config.TextColumn("Cell ID", width="medium"),
            "Cell Type": st.column_config.TextColumn("Type", width="small"),
            "Voltage (V)": st.column_config.NumberColumn("Voltage (V)", format="%.1f"),
            "Current (A)": st.column_config.NumberColumn("Current (A)", format="%.1f"),
            "Temperature (°C)": st.column_config.NumberColumn("Temperature (°C)", format="%.1f"),
            "Capacity (Ah)": st.column_config.NumberColumn("Capacity (Ah)", format="%.2f"),
            "Max Voltage (V)": st.column_config.NumberColumn("Max Voltage (V)", format="%.1f"),
            "Min Voltage (V)": st.column_config.NumberColumn("Min Voltage (V)", format="%.1f"),
        }
    )
    
    # Visualizations section (only show if we have complete data)
    if st.session_state.data_collected:
        st.markdown('<div class="section-header">📈 Data Visualizations</div>', unsafe_allow_html=True)
        
        # Create two columns for charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Bar Chart - Capacity comparison
            fig_bar = px.bar(
                df, 
                x='Cell ID', 
                y='Capacity (Ah)',
                color='Cell Type',
                title='Battery Cell Capacity Comparison',
                color_discrete_map={'lfp': '#ff7f0e', 'mnc': '#1f77b4'}
            )
            fig_bar.update_layout(xaxis_tickangle=-45, height=400)
            st.plotly_chart(fig_bar, use_container_width=True)
        
        with col2:
            # Line Chart - Temperature variation
            fig_line = px.line(
                df.reset_index(), 
                x='index', 
                y='Temperature (°C)',
                color='Cell Type',
                title='Temperature Variation Across Cells',
                markers=True,
                color_discrete_map={'lfp': '#ff7f0e', 'mnc': '#1f77b4'}
            )
            fig_line.update_layout(xaxis_title='Cell Index', height=400)
            st.plotly_chart(fig_line, use_container_width=True)
        
        col3, col4 = st.columns(2)
        
        with col3:
            # Scatter Plot - Voltage vs Current
            fig_scatter = px.scatter(
                df, 
                x='Voltage (V)', 
                y='Current (A)',
                color='Cell Type',
                size='Capacity (Ah)',
                title='Voltage vs Current Relationship',
                hover_data=['Temperature (°C)', 'Capacity (Ah)'],
                color_discrete_map={'lfp': '#ff7f0e', 'mnc': '#1f77b4'}
            )
            fig_scatter.update_layout(height=400)
            st.plotly_chart(fig_scatter, use_container_width=True)
        
        with col4:
            # Box Plot - Capacity distribution
            fig_box = px.box(
                df, 
                x='Cell Type', 
                y='Capacity (Ah)',
                title='Capacity Distribution by Cell Type',
                color='Cell Type',
                color_discrete_map={'lfp': '#ff7f0e', 'mnc': '#1f77b4'}
            )
            fig_box.update_layout(height=400)
            st.plotly_chart(fig_box, use_container_width=True)
        
        # Analysis section
        st.markdown('<div class="section-header">🔍 Data Analysis & Insights</div>', unsafe_allow_html=True)
        
        # Calculate insights
        lfp_data = df[df['Cell Type'] == 'lfp']
        mnc_data = df[df['Cell Type'] == 'mnc']
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📊 Capacity Analysis")
            if len(lfp_data) > 0 and len(mnc_data) > 0:
                lfp_avg_capacity = lfp_data['Capacity (Ah)'].mean()
                mnc_avg_capacity = mnc_data['Capacity (Ah)'].mean()
                
                if lfp_avg_capacity > mnc_avg_capacity:
                    st.success(f"🏆 **LFP cells** have higher average capacity: {lfp_avg_capacity:.2f} Ah vs {mnc_avg_capacity:.2f} Ah")
                else:
                    st.success(f"🏆 **MNC cells** have higher average capacity: {mnc_avg_capacity:.2f} Ah vs {lfp_avg_capacity:.2f} Ah")
            
            # Correlation analysis
            correlation = df['Temperature (°C)'].corr(df['Capacity (Ah)'])
            st.markdown("### 🌡️ Temperature-Capacity Correlation")
            if abs(correlation) > 0.5:
                strength = "Strong" if abs(correlation) > 0.7 else "Moderate"
                direction = "positive" if correlation > 0 else "negative"
                st.info(f"📈 {strength} {direction} correlation: {correlation:.3f}")
            else:
                st.info(f"📊 Weak correlation: {correlation:.3f}")
        
        with col2:
            st.markdown("### ⚡ Voltage Range Analysis")
            
            if len(lfp_data) > 0:
                lfp_range = lfp_data['Max Voltage (V)'].iloc[0] - lfp_data['Min Voltage (V)'].iloc[0]
                st.metric("LFP Voltage Range", f"{lfp_range:.1f} V")
            
            if len(mnc_data) > 0:
                mnc_range = mnc_data['Max Voltage (V)'].iloc[0] - mnc_data['Min Voltage (V)'].iloc[0]
                st.metric("MNC Voltage Range", f"{mnc_range:.1f} V")
            
            # Performance summary
            st.markdown("### 🎯 Performance Summary")
            best_capacity_cell = df.loc[df['Capacity (Ah)'].idxmax()]
            st.success(f"🥇 **Best Performing Cell:** {best_capacity_cell['Cell ID']} ({best_capacity_cell['Capacity (Ah)']:.2f} Ah)")
        
        # Export functionality
        st.markdown('<div class="section-header">💾 Export Data</div>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            csv = df.to_csv(index=False)
            st.download_button(
                label="📄 Download CSV",
                data=csv,
                file_name="battery_cell_data.csv",
                mime="text/csv"
            )
        
        with col2:
            json_data = df.to_json(orient='records', indent=2)
            st.download_button(
                label="📋 Download JSON",
                data=json_data,
                file_name="battery_cell_data.json",
                mime="application/json"
            )
        
        with col3:
            # Summary report
            summary_report = f"""
# Battery Cell Analysis Report

## Overview
- Total Cells Analyzed: {len(df)}
- LFP Cells: {len(lfp_data)}
- MNC Cells: {len(mnc_data)}

## Key Metrics
- Average Capacity: {df['Capacity (Ah)'].mean():.2f} Ah
- Average Temperature: {df['Temperature (°C)'].mean():.1f} °C
- Temperature-Capacity Correlation: {correlation:.3f}

## Best Performing Cell
- Cell ID: {best_capacity_cell['Cell ID']}
- Capacity: {best_capacity_cell['Capacity (Ah)']:.2f} Ah
- Type: {best_capacity_cell['Cell Type']}
"""
            st.download_button(
                label="📊 Download Report",
                data=summary_report,
                file_name="battery_analysis_report.md",
                mime="text/markdown"
            )

else:
    # Welcome message when no data
    st.markdown("""
    ## 👋 Welcome to Battery Cell Data Analysis
    
    This application helps you analyze battery cell performance data with interactive visualizations.
    
    ### 🚀 Getting Started:
    1. Use the sidebar to select cell types (LFP or MNC)
    2. Enter current values for each cell
    3. View real-time data collection progress
    4. Analyze results with interactive charts
    
    ### 📊 Features:
    - **Interactive Data Collection**: Easy-to-use sidebar interface
    - **Real-time Visualization**: Charts update as you add data
    - **Comprehensive Analysis**: Statistical insights and correlations
    - **Export Options**: Download data in multiple formats
    
    **Start by adding your first cell in the sidebar!** ➡️
    """)

# Footer
st.markdown("---")
st.markdown(
    '<div style="text-align: center; color: #666; padding: 1rem;">🔋 Battery Cell Data Analysis Dashboard | Built with Streamlit & Plotly</div>', 
    unsafe_allow_html=True
)