"""
Log viewer utility for the AI-Powered Resume Builder application
"""
import os
import re
from datetime import datetime, timedelta
from typing import List, Dict, Any
import streamlit as st
from config.settings import LOG_FILE

class LogViewer:
    """Utility class for viewing and analyzing application logs"""
    
    def __init__(self, log_file: str = LOG_FILE):
        self.log_file = log_file
    
    def read_logs(self, lines: int = 1000) -> List[str]:
        """
        Read the last N lines from the log file
        
        Args:
            lines: Number of lines to read (default: 1000)
            
        Returns:
            List of log lines
        """
        if not os.path.exists(self.log_file):
            return []
        
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                all_lines = f.readlines()
                return all_lines[-lines:] if len(all_lines) > lines else all_lines
        except Exception as e:
            st.error(f"Error reading log file: {str(e)}")
            return []
    
    def parse_log_line(self, line: str) -> Dict[str, Any]:
        """
        Parse a log line into structured data
        
        Args:
            line: Log line string
            
        Returns:
            Dictionary with parsed log data
        """
        # Default log format: "2024-08-21 10:30:45 - module_name - INFO - message"
        pattern = r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) - ([^-]+) - (\w+) - (.+)'
        match = re.match(pattern, line.strip())
        
        if match:
            timestamp, module, level, message = match.groups()
            return {
                'timestamp': timestamp,
                'module': module,
                'level': level,
                'message': message,
                'raw': line.strip()
            }
        else:
            return {
                'timestamp': '',
                'module': '',
                'level': 'UNKNOWN',
                'message': line.strip(),
                'raw': line.strip()
            }
    
    def filter_logs(self, logs: List[Dict[str, Any]], 
                   level_filter: str = None,
                   module_filter: str = None,
                   search_text: str = None,
                   time_range: str = None) -> List[Dict[str, Any]]:
        """
        Filter logs based on various criteria
        
        Args:
            logs: List of parsed log entries
            level_filter: Log level filter (INFO, ERROR, WARNING, etc.)
            module_filter: Module name filter
            search_text: Text to search in messages
            time_range: Time range filter (last_hour, last_day, last_week)
            
        Returns:
            Filtered list of log entries
        """
        filtered_logs = logs
        
        # Apply level filter
        if level_filter and level_filter != "ALL":
            filtered_logs = [log for log in filtered_logs if log['level'] == level_filter]
        
        # Apply module filter
        if module_filter:
            filtered_logs = [log for log in filtered_logs if module_filter.lower() in log['module'].lower()]
        
        # Apply text search
        if search_text:
            filtered_logs = [log for log in filtered_logs if search_text.lower() in log['message'].lower()]
        
        # Apply time range filter
        if time_range and time_range != "ALL":
            now = datetime.now()
            if time_range == "last_hour":
                cutoff = now - timedelta(hours=1)
            elif time_range == "last_day":
                cutoff = now - timedelta(days=1)
            elif time_range == "last_week":
                cutoff = now - timedelta(weeks=1)
            else:
                cutoff = now
            
            filtered_logs = [
                log for log in filtered_logs 
                if log['timestamp'] and datetime.strptime(log['timestamp'], '%Y-%m-%d %H:%M:%S') >= cutoff
            ]
        
        return filtered_logs
    
    def get_log_statistics(self, logs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get statistics about the logs
        
        Args:
            logs: List of parsed log entries
            
        Returns:
            Dictionary with log statistics
        """
        if not logs:
            return {}
        
        stats = {
            'total_entries': len(logs),
            'levels': {},
            'modules': {},
            'time_range': {}
        }
        
        # Count by level
        for log in logs:
            level = log['level']
            stats['levels'][level] = stats['levels'].get(level, 0) + 1
        
        # Count by module
        for log in logs:
            module = log['module']
            stats['modules'][module] = stats['modules'].get(module, 0) + 1
        
        # Time range
        if logs:
            timestamps = [log['timestamp'] for log in logs if log['timestamp']]
            if timestamps:
                try:
                    start_time = min(timestamps)
                    end_time = max(timestamps)
                    stats['time_range'] = {
                        'start': start_time,
                        'end': end_time
                    }
                except:
                    pass
        
        return stats
    
    def display_logs_in_streamlit(self):
        """
        Display logs in Streamlit interface with filtering options
        """
        st.subheader("📋 Application Logs")
        
        # Check if log file exists
        if not os.path.exists(self.log_file):
            st.warning(f"Log file not found: {self.log_file}")
            return
        
        # Read logs
        raw_logs = self.read_logs(2000)  # Read last 2000 lines
        if not raw_logs:
            st.info("No logs found")
            return
        
        # Parse logs
        parsed_logs = [self.parse_log_line(line) for line in raw_logs]
        
        # Filtering options
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            # Level filter
            levels = ["ALL"] + list(set(log['level'] for log in parsed_logs if log['level']))
            level_filter = st.selectbox("Log Level", levels)
        
        with col2:
            # Module filter
            modules = ["ALL"] + list(set(log['module'] for log in parsed_logs if log['module']))
            module_filter = st.selectbox("Module", modules)
        
        with col3:
            # Time range filter
            time_ranges = ["ALL", "last_hour", "last_day", "last_week"]
            time_range = st.selectbox("Time Range", time_ranges)
        
        with col4:
            # Search text
            search_text = st.text_input("Search", placeholder="Search in messages...")
        
        # Apply filters
        filtered_logs = self.filter_logs(
            parsed_logs, 
            level_filter if level_filter != "ALL" else None,
            module_filter if module_filter != "ALL" else None,
            search_text if search_text else None,
            time_range if time_range != "ALL" else None
        )
        
        # Display statistics
        stats = self.get_log_statistics(filtered_logs)
        if stats:
            st.info(f"📊 Showing {stats['total_entries']} log entries")
            
            # Show level distribution
            if stats['levels']:
                level_cols = st.columns(len(stats['levels']))
                for i, (level, count) in enumerate(stats['levels'].items()):
                    with level_cols[i]:
                        st.metric(level, count)
        
        # Display logs
        if filtered_logs:
            # Create a text area with logs
            log_text = "\n".join([log['raw'] for log in filtered_logs])
            
            # Add download button
            if st.button("📥 Download Filtered Logs"):
                st.download_button(
                    label="Download",
                    data=log_text,
                    file_name=f"filtered_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain"
                )
            
            # Display logs in expandable sections
            st.subheader("📄 Log Entries")
            
            # Group logs by date for better organization
            logs_by_date = {}
            for log in filtered_logs:
                if log['timestamp']:
                    date = log['timestamp'].split()[0]
                    if date not in logs_by_date:
                        logs_by_date[date] = []
                    logs_by_date[date].append(log)
                else:
                    if 'Unknown' not in logs_by_date:
                        logs_by_date['Unknown'] = []
                    logs_by_date['Unknown'].append(log)
            
            # Display logs grouped by date
            for date, date_logs in logs_by_date.items():
                with st.expander(f"📅 {date} ({len(date_logs)} entries)", expanded=True):
                    for log in date_logs:
                        # Color code by level
                        if log['level'] == 'ERROR':
                            st.error(f"**{log['timestamp']}** - {log['module']} - {log['message']}")
                        elif log['level'] == 'WARNING':
                            st.warning(f"**{log['timestamp']}** - {log['module']} - {log['message']}")
                        elif log['level'] == 'INFO':
                            st.info(f"**{log['timestamp']}** - {log['module']} - {log['message']}")
                        else:
                            st.text(f"**{log['timestamp']}** - {log['module']} - {log['message']}")
        else:
            st.info("No logs match the current filters")
    
    def get_recent_errors(self, hours: int = 24) -> List[Dict[str, Any]]:
        """
        Get recent error logs
        
        Args:
            hours: Number of hours to look back
            
        Returns:
            List of error log entries
        """
        raw_logs = self.read_logs(5000)  # Read more lines for error search
        parsed_logs = [self.parse_log_line(line) for line in raw_logs]
        
        # Filter for errors in the last N hours
        cutoff = datetime.now() - timedelta(hours=hours)
        error_logs = []
        
        for log in parsed_logs:
            if log['level'] == 'ERROR' and log['timestamp']:
                try:
                    log_time = datetime.strptime(log['timestamp'], '%Y-%m-%d %H:%M:%S')
                    if log_time >= cutoff:
                        error_logs.append(log)
                except:
                    pass
        
        return error_logs
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """
        Extract performance metrics from logs
        
        Returns:
            Dictionary with performance metrics
        """
        raw_logs = self.read_logs(10000)  # Read more lines for performance analysis
        parsed_logs = [self.parse_log_line(line) for line in raw_logs]
        
        metrics = {
            'workflow_durations': [],
            'api_calls': [],
            'processing_times': []
        }
        
        for log in parsed_logs:
            message = log['message']
            
            # Extract workflow durations
            if 'WORKFLOW COMPLETED' in message:
                duration_match = re.search(r'Duration: ([\d.]+) seconds', message)
                if duration_match:
                    metrics['workflow_durations'].append(float(duration_match.group(1)))
            
            # Extract API call durations
            elif 'API CALL' in message:
                duration_match = re.search(r'\(([\d.]+)s\)', message)
                if duration_match:
                    metrics['api_calls'].append(float(duration_match.group(1)))
            
            # Extract processing times
            elif 'PERFORMANCE' in message:
                duration_match = re.search(r'([\d.]+)s', message)
                if duration_match:
                    metrics['processing_times'].append(float(duration_match.group(1)))
        
        return metrics
