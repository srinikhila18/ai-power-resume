"""
Logging utility for the AI-Powered Resume Builder application
"""
import os
import logging
import logging.handlers
from datetime import datetime
from config.settings import (
    LOG_LEVEL, LOG_FORMAT, LOG_FILE, LOG_MAX_SIZE, 
    LOG_BACKUP_COUNT, LOG_ENABLE_CONSOLE, LOG_ENABLE_FILE
)

def setup_logger(name: str = "resume_builder") -> logging.Logger:
    """
    Set up a logger with both file and console handlers
    
    Args:
        name: Logger name
        
    Returns:
        Configured logger instance
    """
    # Create logs directory if it doesn't exist
    log_dir = os.path.dirname(LOG_FILE)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, LOG_LEVEL.upper()))
    
    # Clear existing handlers to avoid duplicates
    logger.handlers.clear()
    
    # Create formatter
    formatter = logging.Formatter(LOG_FORMAT)
    
    # File handler with rotation
    if LOG_ENABLE_FILE:
        file_handler = logging.handlers.RotatingFileHandler(
            LOG_FILE,
            maxBytes=LOG_MAX_SIZE,
            backupCount=LOG_BACKUP_COUNT,
            encoding='utf-8'
        )
        file_handler.setLevel(getattr(logging, LOG_LEVEL.upper()))
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    # Console handler
    if LOG_ENABLE_CONSOLE:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(getattr(logging, LOG_LEVEL.upper()))
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    return logger

def get_logger(name: str = None) -> logging.Logger:
    """
    Get a logger instance
    
    Args:
        name: Logger name (optional)
        
    Returns:
        Logger instance
    """
    if name:
        return logging.getLogger(name)
    return logging.getLogger("resume_builder")

def log_workflow_start(logger: logging.Logger, workflow_name: str, **kwargs):
    """
    Log workflow start with parameters
    
    Args:
        logger: Logger instance
        workflow_name: Name of the workflow
        **kwargs: Additional parameters to log
    """
    logger.info("=" * 80)
    logger.info(f"🚀 WORKFLOW STARTED: {workflow_name}")
    logger.info(f"⏰ Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    if kwargs:
        logger.info("📋 Parameters:")
        for key, value in kwargs.items():
            logger.info(f"   - {key}: {value}")
    logger.info("=" * 80)

def log_workflow_end(logger: logging.Logger, workflow_name: str, duration: float, **kwargs):
    """
    Log workflow completion with results
    
    Args:
        logger: Logger instance
        workflow_name: Name of the workflow
        duration: Duration in seconds
        **kwargs: Additional results to log
    """
    logger.info("=" * 80)
    logger.info(f"✅ WORKFLOW COMPLETED: {workflow_name}")
    logger.info(f"⏱️ Duration: {duration:.2f} seconds")
    logger.info(f"⏰ Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    if kwargs:
        logger.info("📊 Results:")
        for key, value in kwargs.items():
            logger.info(f"   - {key}: {value}")
    logger.info("=" * 80)

def log_agent_start(logger: logging.Logger, agent_name: str, **kwargs):
    """
    Log agent execution start
    
    Args:
        logger: Logger instance
        agent_name: Name of the agent
        **kwargs: Additional parameters to log
    """
    logger.info(f"🔧 AGENT STARTED: {agent_name}")
    if kwargs:
        for key, value in kwargs.items():
            logger.info(f"   📋 {key}: {value}")

def log_agent_end(logger: logging.Logger, agent_name: str, duration: float, **kwargs):
    """
    Log agent execution completion
    
    Args:
        logger: Logger instance
        agent_name: Name of the agent
        duration: Duration in seconds
        **kwargs: Additional results to log
    """
    logger.info(f"✅ AGENT COMPLETED: {agent_name} ({duration:.2f}s)")
    if kwargs:
        for key, value in kwargs.items():
            logger.info(f"   📊 {key}: {value}")

def log_error(logger: logging.Logger, error: Exception, context: str = ""):
    """
    Log error with context
    
    Args:
        logger: Logger instance
        error: Exception object
        context: Additional context information
    """
    logger.error(f"❌ ERROR in {context}: {str(error)}")
    logger.error(f"🔍 Error type: {type(error).__name__}")
    logger.error(f"📍 Error location: {error.__traceback__.tb_frame.f_code.co_filename}:{error.__traceback__.tb_lineno}")

def log_performance(logger: logging.Logger, operation: str, duration: float, **kwargs):
    """
    Log performance metrics
    
    Args:
        logger: Logger instance
        operation: Name of the operation
        duration: Duration in seconds
        **kwargs: Additional metrics
    """
    logger.info(f"⚡ PERFORMANCE: {operation} - {duration:.3f}s")
    if kwargs:
        for key, value in kwargs.items():
            logger.info(f"   📈 {key}: {value}")

def log_data_flow(logger: logging.Logger, stage: str, data_type: str, count: int, **kwargs):
    """
    Log data flow information
    
    Args:
        logger: Logger instance
        stage: Processing stage
        data_type: Type of data
        count: Number of items
        **kwargs: Additional data information
    """
    logger.info(f"📊 DATA FLOW: {stage} - {data_type}: {count}")
    if kwargs:
        for key, value in kwargs.items():
            logger.info(f"   📋 {key}: {value}")

def log_api_call(logger: logging.Logger, api_name: str, status: str, duration: float, **kwargs):
    """
    Log API call information
    
    Args:
        logger: Logger instance
        api_name: Name of the API
        status: Call status (success/error)
        duration: Duration in seconds
        **kwargs: Additional API information
    """
    status_icon = "✅" if status == "success" else "❌"
    logger.info(f"{status_icon} API CALL: {api_name} - {status} ({duration:.3f}s)")
    if kwargs:
        for key, value in kwargs.items():
            logger.info(f"   🔗 {key}: {value}")

def log_user_action(logger: logging.Logger, action: str, user_info: str = "", **kwargs):
    """
    Log user actions
    
    Args:
        logger: Logger instance
        action: User action
        user_info: User information
        **kwargs: Additional action details
    """
    logger.info(f"👤 USER ACTION: {action}")
    if user_info:
        logger.info(f"   👤 User: {user_info}")
    if kwargs:
        for key, value in kwargs.items():
            logger.info(f"   📝 {key}: {value}")

def log_system_info(logger: logging.Logger):
    """
    Log system information
    
    Args:
        logger: Logger instance
    """
    import platform
    import psutil
    
    logger.info("🖥️ SYSTEM INFORMATION:")
    logger.info(f"   💻 OS: {platform.system()} {platform.release()}")
    logger.info(f"   🐍 Python: {platform.python_version()}")
    logger.info(f"   💾 Memory: {psutil.virtual_memory().total // (1024**3)} GB")
    logger.info(f"   💽 Disk: {psutil.disk_usage('/').total // (1024**3)} GB")

def cleanup_old_logs(log_dir: str = "logs", days_to_keep: int = 30):
    """
    Clean up old log files
    
    Args:
        log_dir: Log directory path
        days_to_keep: Number of days to keep logs
    """
    import glob
    import time
    
    if not os.path.exists(log_dir):
        return
    
    current_time = time.time()
    cutoff_time = current_time - (days_to_keep * 24 * 60 * 60)
    
    for log_file in glob.glob(os.path.join(log_dir, "*.log*")):
        if os.path.getmtime(log_file) < cutoff_time:
            try:
                os.remove(log_file)
                print(f"🗑️ Removed old log file: {log_file}")
            except Exception as e:
                print(f"❌ Failed to remove old log file {log_file}: {e}")

# Initialize the main logger
main_logger = setup_logger("resume_builder")
