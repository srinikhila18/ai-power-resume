#!/usr/bin/env python3
"""
Standalone Log Viewer for AI-Powered Resume Builder Application

This script allows you to view and analyze application logs without using Streamlit.
Run this script directly to view logs in the terminal.

Usage:
    python view_logs.py [options]

Options:
    --file LOG_FILE     Specify log file path (default: logs/app.log)
    --lines N           Number of lines to display (default: 100)
    --level LEVEL       Filter by log level (INFO, ERROR, WARNING, DEBUG)
    --search TEXT       Search for text in log messages
    --errors            Show only error logs
    --recent N          Show logs from last N hours
    --stats             Show log statistics
    --export FILE       Export filtered logs to file
    --help              Show this help message
"""

import os
import sys
import argparse
import re
from datetime import datetime, timedelta
from typing import List, Dict, Any
from config.settings import LOG_FILE

class TerminalLogViewer:
    """Terminal-based log viewer for the AI-Powered Resume Builder application"""
    
    def __init__(self, log_file: str = LOG_FILE):
        self.log_file = log_file
    
    def read_logs(self, lines: int = 1000) -> List[str]:
        """Read the last N lines from the log file"""
        if not os.path.exists(self.log_file):
            print(f"❌ Log file not found: {self.log_file}")
            return []
        
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                all_lines = f.readlines()
                return all_lines[-lines:] if len(all_lines) > lines else all_lines
        except Exception as e:
            print(f"❌ Error reading log file: {str(e)}")
            return []
    
    def parse_log_line(self, line: str) -> Dict[str, Any]:
        """Parse a log line into structured data"""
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
                   search_text: str = None,
                   hours: int = None) -> List[Dict[str, Any]]:
        """Filter logs based on criteria"""
        filtered_logs = logs
        
        # Apply level filter
        if level_filter:
            filtered_logs = [log for log in filtered_logs if log['level'] == level_filter.upper()]
        
        # Apply text search
        if search_text:
            filtered_logs = [log for log in filtered_logs if search_text.lower() in log['message'].lower()]
        
        # Apply time filter
        if hours:
            cutoff = datetime.now() - timedelta(hours=hours)
            filtered_logs = [
                log for log in filtered_logs 
                if log['timestamp'] and datetime.strptime(log['timestamp'], '%Y-%m-%d %H:%M:%S') >= cutoff
            ]
        
        return filtered_logs
    
    def get_statistics(self, logs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get statistics about the logs"""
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
    
    def display_logs(self, logs: List[Dict[str, Any]], show_stats: bool = False):
        """Display logs in terminal with color coding"""
        if not logs:
            print("📭 No logs found matching the criteria")
            return
        
        # Show statistics if requested
        if show_stats:
            stats = self.get_statistics(logs)
            print("\n" + "="*80)
            print("📊 LOG STATISTICS")
            print("="*80)
            print(f"Total entries: {stats['total_entries']}")
            
            if stats['levels']:
                print("\n📈 By Level:")
                for level, count in stats['levels'].items():
                    print(f"  {level}: {count}")
            
            if stats['modules']:
                print("\n🏷️ By Module:")
                for module, count in sorted(stats['modules'].items(), key=lambda x: x[1], reverse=True)[:10]:
                    print(f"  {module}: {count}")
            
            if stats['time_range']:
                print(f"\n⏰ Time Range: {stats['time_range']['start']} to {stats['time_range']['end']}")
        
        # Display logs
        print("\n" + "="*80)
        print("📋 LOG ENTRIES")
        print("="*80)
        
        # Group logs by date
        logs_by_date = {}
        for log in logs:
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
            print(f"\n📅 {date} ({len(date_logs)} entries)")
            print("-" * 60)
            
            for log in date_logs:
                timestamp = log['timestamp'] or 'N/A'
                module = log['module'] or 'N/A'
                level = log['level']
                message = log['message']
                
                # Color coding for different levels
                if level == 'ERROR':
                    print(f"❌ {timestamp} - {module} - {message}")
                elif level == 'WARNING':
                    print(f"⚠️ {timestamp} - {module} - {message}")
                elif level == 'INFO':
                    print(f"ℹ️ {timestamp} - {module} - {message}")
                elif level == 'DEBUG':
                    print(f"🔍 {timestamp} - {module} - {message}")
                else:
                    print(f"📝 {timestamp} - {module} - {message}")
    
    def export_logs(self, logs: List[Dict[str, Any]], filename: str):
        """Export filtered logs to a file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("AI-Powered Resume Builder - Application Logs\n")
                f.write("=" * 50 + "\n")
                f.write(f"Exported on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Total entries: {len(logs)}\n\n")
                
                for log in logs:
                    f.write(log['raw'] + '\n')
            
            print(f"✅ Logs exported to: {filename}")
        except Exception as e:
            print(f"❌ Error exporting logs: {str(e)}")
    
    def get_recent_errors(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Get recent error logs"""
        raw_logs = self.read_logs(5000)
        parsed_logs = [self.parse_log_line(line) for line in raw_logs]
        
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

def main():
    """Main function for the standalone log viewer"""
    parser = argparse.ArgumentParser(
        description="View logs from the AI-Powered Resume Builder application",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    parser.add_argument('--file', default=LOG_FILE, help='Log file path')
    parser.add_argument('--lines', type=int, default=100, help='Number of lines to display')
    parser.add_argument('--level', help='Filter by log level (INFO, ERROR, WARNING, DEBUG)')
    parser.add_argument('--search', help='Search for text in log messages')
    parser.add_argument('--errors', action='store_true', help='Show only error logs')
    parser.add_argument('--recent', type=int, help='Show logs from last N hours')
    parser.add_argument('--stats', action='store_true', help='Show log statistics')
    parser.add_argument('--export', help='Export filtered logs to file')
    
    args = parser.parse_args()
    
    # Initialize log viewer
    viewer = TerminalLogViewer(args.file)
    
    # Read logs
    raw_logs = viewer.read_logs(args.lines)
    if not raw_logs:
        print("❌ No logs found or error reading log file")
        sys.exit(1)
    
    # Parse logs
    parsed_logs = [viewer.parse_log_line(line) for line in raw_logs]
    
    # Apply filters
    filtered_logs = parsed_logs
    
    if args.errors:
        filtered_logs = viewer.filter_logs(parsed_logs, level_filter='ERROR')
    elif args.level:
        filtered_logs = viewer.filter_logs(parsed_logs, level_filter=args.level)
    
    if args.search:
        filtered_logs = viewer.filter_logs(filtered_logs, search_text=args.search)
    
    if args.recent:
        filtered_logs = viewer.filter_logs(filtered_logs, hours=args.recent)
    
    # Display logs
    viewer.display_logs(filtered_logs, show_stats=args.stats)
    
    # Export if requested
    if args.export:
        viewer.export_logs(filtered_logs, args.export)
    
    print(f"\n📊 Displayed {len(filtered_logs)} log entries")

if __name__ == "__main__":
    main()
