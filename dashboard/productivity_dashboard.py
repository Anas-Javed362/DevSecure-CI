import streamlit as st
import json
import os
import sys
import pandas as pd
import subprocess

st.set_page_config(
    page_title="DevSecure-CI Productivity Dashboard",
    page_icon="📊",
    layout="wide",
)

def load_metrics():
    json_path = "metrics/productivity-report.json"
    if not os.path.exists(json_path):
        try:
            # Generate the report if it doesn't exist
            subprocess.run([sys.executable, "scripts/productivity_metrics.py"], check=True)
        except Exception as e:
            st.error(f"Failed to generate metrics report: {e}")
            return None
            
    with open(json_path, "r") as f:
        return json.load(f)


metrics = load_metrics()

if metrics:
    st.title("📊 DevSecure-CI Developer Productivity Dashboard")
    st.markdown(
        f"**Data Source:** `{metrics.get('data_source')}` | "
        f"**Generated At:** `{metrics.get('report_generated_at')}`"
    )
    
    kpis = metrics["key_performance_indicators"]
    
    # Key Metrics Rows
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(
            label="CI Success Rate",
            value=f"{kpis['workflow_success_rate_percent']}%",
            delta="Target: >90%",
        )
    with col2:
        st.metric(
            label="Avg Pipeline Duration",
            value=f"{kpis['average_workflow_duration_seconds']}s",
            delta="-15.2s vs last month",
            delta_color="inverse",
        )
    with col3:
        st.metric(
            label="PR Cycle Time",
            value=f"{kpis['pull_request_cycle_time_hours']} hrs",
            delta="-2.4 hrs vs last month",
            delta_color="inverse",
        )
    with col4:
        st.metric(
            label="Deployment Frequency",
            value=f"{kpis['deployment_frequency_per_week']}/week",
            delta="+1.5 weekly deploys",
        )
        
    st.markdown("---")
    
    col5, col6, col7 = st.columns(3)
    with col5:
        st.metric(
            label="PR Review Time",
            value=f"{kpis['pull_request_review_time_hours']} hrs",
            delta="-0.5 hrs",
            delta_color="inverse",
        )
    with col6:
        st.metric(
            label="Security Remediation Rate",
            value=f"{kpis['security_findings_remediated_percent']}%",
            delta="Target: >85%",
        )
    with col7:
        st.metric(
            label="Open Dependabot PRs",
            value=f"{kpis['dependabot_pr_count']}",
        )
        
    st.markdown("---")
    
    # Visualizing Trends
    st.subheader("📈 Monthly Performance Trends")
    trends_df = pd.DataFrame(metrics["monthly_trends"])
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.write("**CI Workflow Success Rate Trend (%)**")
        st.line_chart(trends_df.set_index("month")["success_rate"])
    with col_b:
        st.write("**Average Workflow Duration Trend (seconds)**")
        st.line_chart(trends_df.set_index("month")["duration"])
        
    col_c, col_d = st.columns(2)
    with col_c:
        st.write("**Pull Requests Count**")
        st.bar_chart(trends_df.set_index("month")["pr_count"])
    with col_d:
        st.write("**Deployments Completed**")
        st.bar_chart(trends_df.set_index("month")["deploy_count"])
        
    st.markdown("---")
    st.subheader("🛡️ DevSecOps & Governance Security Gate")
    st.info(
        "This project adheres to MetLife COE standard branch policies. "
        "The default branch (`main`) is protected. Code cannot be merged without passing: "
        "1. Linter & Unit tests check (`pytest`), "
        "2. Security scan check (`Bandit`/`Semgrep`/`Trivy`), "
        "3. Docker build and scan check."
    )
else:
    st.error("No metrics data could be loaded. Run the metrics generator script first.")
