#!/usr/bin/env python3
"""
Project Index Dashboard - Streamlit Web Application
ver 20251020050703.2

VERSION HISTORY:
20251020050703.2 - Initial version with Streamlit dashboard
"""

import streamlit as st
import sqlite3
import pandas as pd
import os
from datetime import datetime
from pathlib import Path

# Configuration
INDEX_DIR = os.environ.get('PROJSCAN_INDEX_DIR', os.path.expanduser('~/Projects/_INDEX'))
DB_FILE = os.path.join(INDEX_DIR, 'registry.db')

# Page configuration
st.set_page_config(
    page_title="Project Index Dashboard",
    page_icon="📁",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_resource
def get_connection():
    """Get database connection"""
    if not os.path.exists(DB_FILE):
        st.error(f"Database not found: {DB_FILE}")
        st.info("Run `bash setup.sh` to create the database")
        st.stop()
    return sqlite3.connect(DB_FILE, check_same_thread=False)

def load_data():
    """Load project data from database"""
    conn = get_connection()
    query = "SELECT * FROM projects ORDER BY fs_last_epoch DESC"
    df = pd.read_sql_query(query, conn)
    return df

def format_timestamp(epoch):
    """Convert epoch timestamp to readable format"""
    if epoch and epoch > 0:
        return datetime.fromtimestamp(epoch).strftime('%Y-%m-%d %H:%M')
    return "N/A"

def format_size(kb):
    """Format size in KB to human readable"""
    if kb < 1024:
        return f"{kb} KB"
    elif kb < 1024 * 1024:
        return f"{kb/1024:.1f} MB"
    else:
        return f"{kb/(1024*1024):.2f} GB"

def read_readme(project_path):
    """Read README.md from project directory"""
    readme_files = ['README.md', 'readme.md', 'Readme.md', 'README.MD']
    
    for readme_name in readme_files:
        readme_path = os.path.join(project_path, readme_name)
        if os.path.exists(readme_path):
            try:
                with open(readme_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    # Limit preview to first 5000 characters
                    if len(content) > 5000:
                        content = content[:5000] + "\n\n... (truncated)"
                    return content
            except Exception as e:
                return f"Error reading README: {e}"
    
    return "No README.md found in this project."

def main():
    st.title("📁 Project Index Dashboard")
    st.markdown("---")
    
    # Load data
    df = load_data()
    
    if df.empty:
        st.warning("No projects found in database. Run a scan first!")
        return
    
    # Sidebar filters
    st.sidebar.header("🔍 Filters")
    
    # Git filter
    git_filter = st.sidebar.selectbox(
        "Git Status",
        ["All", "Git repos only", "Non-git only"]
    )
    
    if git_filter == "Git repos only":
        df = df[df['is_git'] == 'yes']
    elif git_filter == "Non-git only":
        df = df[df['is_git'] == 'no']
    
    # Search filter
    search_term = st.sidebar.text_input("Search projects", "")
    if search_term:
        df = df[df['name'].str.contains(search_term, case=False, na=False)]
    
    # Size filter
    min_size = st.sidebar.slider(
        "Minimum size (MB)",
        0, int(df['size_kb'].max() / 1024), 0
    )
    df = df[df['size_kb'] >= min_size * 1024]
    
    # Top metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Projects", len(df))
    
    with col2:
        git_count = len(df[df['is_git'] == 'yes'])
        st.metric("Git Repos", git_count)
    
    with col3:
        total_size_gb = df['size_kb'].sum() / (1024 * 1024)
        st.metric("Total Size", f"{total_size_gb:.2f} GB")
    
    with col4:
        dirty_count = len(df[df['git_dirty'] > 0])
        st.metric("Dirty Repos", dirty_count)
    
    with col5:
        # Find duplicate hash fingerprints
        duplicates = df['hash_fingerprint'].value_counts()
        duplicate_groups = len(duplicates[duplicates > 1])
        st.metric("Duplicate Clusters", duplicate_groups)
    
    st.markdown("---")
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["📋 All Projects", "🔄 Duplicates", "📊 Statistics"])
    
    with tab1:
        st.subheader("All Projects")
        
        # Prepare display dataframe
        display_df = df.copy()
        display_df['last_modified'] = display_df['fs_last_epoch'].apply(format_timestamp)
        display_df['size'] = display_df['size_kb'].apply(format_size)
        display_df['last_commit'] = display_df['git_last_commit_epoch'].apply(format_timestamp)
        
        # Select columns to display
        columns_to_show = [
            'name', 'is_git', 'git_branch', 'git_dirty', 
            'last_modified', 'last_commit', 'size', 'files_count', 'abs_path'
        ]
        
        # Display table
        st.dataframe(
            display_df[columns_to_show],
            width='stretch',
            hide_index=True,
            column_config={
                "name": st.column_config.TextColumn("Project Name", width="medium"),
                "is_git": st.column_config.TextColumn("Git", width="small"),
                "git_branch": st.column_config.TextColumn("Branch", width="small"),
                "git_dirty": st.column_config.NumberColumn("Dirty Files", width="small"),
                "last_modified": st.column_config.TextColumn("Last Modified", width="medium"),
                "last_commit": st.column_config.TextColumn("Last Commit", width="medium"),
                "size": st.column_config.TextColumn("Size", width="small"),
                "files_count": st.column_config.NumberColumn("Files", width="small"),
                "abs_path": st.column_config.TextColumn("Path", width="large"),
            }
        )
        
        # README Preview Section
        st.markdown("---")
        st.subheader("📄 README Preview")
        
        # Project selector
        project_names = display_df['name'].tolist()
        selected_project = st.selectbox(
            "Select a project to preview its README",
            options=project_names,
            index=0 if len(project_names) > 0 else None
        )
        
        if selected_project:
            # Get the project path
            project_row = display_df[display_df['name'] == selected_project].iloc[0]
            project_path = project_row['abs_path']
            
            # Display project info
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Path", project_path)
            with col2:
                st.metric("Size", project_row['size'])
            with col3:
                st.metric("Files", project_row['files_count'])
            
            # Read and display README
            readme_content = read_readme(project_path)
            
            if readme_content.startswith("No README"):
                st.info(readme_content)
            elif readme_content.startswith("Error"):
                st.error(readme_content)
            else:
                # Display README in markdown
                with st.expander("📖 View README.md", expanded=True):
                    st.markdown(readme_content)
    
    with tab2:
        st.subheader("🔄 Duplicate Hash Clusters")
        st.caption("Projects with identical hash fingerprints may be copies or restarts")
        
        # Find duplicates
        duplicate_hashes = df['hash_fingerprint'].value_counts()
        duplicate_hashes = duplicate_hashes[duplicate_hashes > 1]
        
        if len(duplicate_hashes) == 0:
            st.info("No duplicate projects found!")
        else:
            for hash_val, count in duplicate_hashes.items():
                with st.expander(f"📦 Cluster: {hash_val[:12]}... ({count} projects)"):
                    cluster_df = df[df['hash_fingerprint'] == hash_val]
                    cluster_display = cluster_df[['name', 'abs_path', 'size_kb', 'last_indexed_at']].copy()
                    cluster_display['size'] = cluster_display['size_kb'].apply(format_size)
                    st.dataframe(
                        cluster_display[['name', 'abs_path', 'size']],
                        width='stretch',
                        hide_index=True
                    )
    
    with tab3:
        st.subheader("📊 Statistics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### By Git Status")
            git_stats = df['is_git'].value_counts()
            st.bar_chart(git_stats)
            
            st.markdown("#### Top 10 Largest Projects")
            top_10 = df.nlargest(10, 'size_kb')[['name', 'size_kb']].copy()
            top_10['size_mb'] = top_10['size_kb'] / 1024
            st.bar_chart(top_10.set_index('name')['size_mb'])
        
        with col2:
            st.markdown("#### Projects by Branch")
            git_projects = df[df['is_git'] == 'yes']
            if not git_projects.empty:
                branch_stats = git_projects['git_branch'].value_counts().head(10)
                st.bar_chart(branch_stats)
            
            st.markdown("#### Top 10 by File Count")
            top_files = df.nlargest(10, 'files_count')[['name', 'files_count']]
            st.bar_chart(top_files.set_index('name'))
    
    # Footer
    st.markdown("---")
    st.caption(f"Database: {DB_FILE} | Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == '__main__':
    main()

