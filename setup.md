# 🚀 Setup Guide - AI-Powered Resume Builder

This guide provides step-by-step instructions to set up and run the AI-Powered Resume Builder with Job Matching System.

## 📋 Prerequisites

### System Requirements
- **Operating System**: Windows 10/11, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **Python**: Python 3.8 or higher (3.9+ recommended)
- **Memory**: Minimum 4GB RAM (8GB+ recommended)
- **Storage**: At least 2GB free disk space
- **Internet**: Required for downloading dependencies and API access

### Required Accounts
- **Google Gemini API**: Free account with API key
  - Visit: https://makersuite.google.com/app/apikey
  - Create a new API key for the Gemini models

## 🛠️ Installation Steps

### Step 1: Clone or Download the Project

```bash
# Option 1: Clone from repository (if available)
git clone <repository-url>
cd resume

# Option 2: Download and extract ZIP file
# Extract the project files to your desired directory
cd resume
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Python Dependencies

```bash
# Install all required packages
pip install -r requirements.txt
```

**Note**: If you encounter compilation errors on Windows, try:
```bash
# Install Microsoft Visual C++ Build Tools first
# Then install packages individually:
pip install streamlit
pip install reportlab
pip install PyPDF2
pip install pdfplumber
pip install google-generativeai
pip install langchain
pip install langchain-google-genai
pip install chromadb
pip install spacy
pip install plotly
pip install networkx
pip install python-dotenv
pip install psutil
```

### Step 4: Install spaCy Language Model

```bash
# Download the English language model for NER
python -m spacy download en_core_web_sm
```

### Step 5: Set Up Environment Variables

1. **Copy the example environment file**:
   ```bash
   cp env_example.txt .env
   ```

2. **Edit the `.env` file** and add your Gemini API key:
   ```bash
   # Open .env file in your text editor
   # Add your API key:
   GOOGLE_API_KEY=your_actual_api_key_here
   ```

3. **Alternative**: Set environment variable directly:
   ```bash
   # On Windows:
   set GOOGLE_API_KEY=your_actual_api_key_here
   
   # On macOS/Linux:
   export GOOGLE_API_KEY=your_actual_api_key_here
   ```

### Step 6: Create Required Directories

```bash
# Create logs directory for application logs
mkdir logs

# Create data directory for ChromaDB (if needed)
mkdir -p data/chroma_db
```

## 🚀 Running the Application

### Method 1: Streamlit Web Interface

```bash
# Start the main application
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`

### Method 2: Standalone Log Viewer

```bash
# View application logs in terminal
python view_logs.py

# View only error logs
python view_logs.py --errors

# View logs from last 24 hours
python view_logs.py --recent 24

# Get help
python view_logs.py --help
```

## 📱 Using the Application

### 1. Initial Setup
1. Open the application in your browser
2. Enter your Gemini API key in the sidebar
3. Configure settings as needed (max files, similarity threshold, etc.)

### 2. Upload Resumes
1. Go to the "📤 Upload & Match" tab
2. Click "Browse files" to upload PDF resumes
3. You can upload up to 20 PDF files simultaneously
4. Each file should be under 10MB

### 3. Input Job Description
1. In the right column, paste the job description text
2. Include detailed requirements, skills, and responsibilities
3. The system will automatically extract skills and requirements

### 4. Run Analysis
1. Click "🚀 Start Resume Matching" button
2. Monitor the progress in real-time
3. View detailed logs in the "📋 Logs" tab if needed

### 5. View Results
1. **Matching Results**: See ranked resumes with scores
2. **Detailed Analysis**: View score distribution and skill gaps
3. **Resume Builder**: Create new resumes with structured forms

## 🔧 Configuration Options

### Application Settings (`config/settings.py`)

```python
# AI Models
GEMINI_MODEL = "gemini-2.0-flash"           # Text generation model
EMBEDDING_MODEL = "embedding-001"           # Embedding model

# Matching Thresholds
SIMILARITY_THRESHOLD = 0.2                  # Minimum similarity score
MIN_MATCH_SCORE = 0.1                       # Minimum match score

# File Limits
MAX_UPLOAD_SIZE = 10 * 1024 * 1024         # 10MB per file
MAX_FILES = 20                              # Maximum files per batch

# Logging
LOG_LEVEL = "INFO"                          # Log level (DEBUG, INFO, WARNING, ERROR)
LOG_FILE = "logs/app.log"                   # Log file location
```

### Streamlit Settings (Sidebar)
- **Max Resume Files**: 1-50 (default: 20)
- **Top K Results**: 1-20 (default: 5)
- **Similarity Threshold**: 0.0-1.0 (default: 0.7)

## 🐛 Troubleshooting

### Common Issues and Solutions

#### 1. Import Errors
```bash
# Solution: Reinstall dependencies
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

#### 2. spaCy Model Not Found
```bash
# Solution: Download the model
python -m spacy download en_core_web_sm

# Verify installation
python -c "import spacy; nlp = spacy.load('en_core_web_sm'); print('Model loaded successfully')"
```

#### 3. API Key Issues
```bash
# Check if API key is set
echo $GOOGLE_API_KEY  # On macOS/Linux
echo %GOOGLE_API_KEY% # On Windows

# Set API key if not found
export GOOGLE_API_KEY=your_key_here  # macOS/Linux
set GOOGLE_API_KEY=your_key_here     # Windows
```

#### 4. Port Already in Use
```bash
# Solution: Use different port
streamlit run app.py --server.port 8502
```

#### 5. Memory Issues
```bash
# Solution: Reduce batch size in settings
# Edit config/settings.py and reduce MAX_FILES
MAX_FILES = 10  # Instead of 20
```

#### 6. ChromaDB Errors
```bash
# Solution: Clear ChromaDB data
rm -rf data/chroma_db/*
# Restart the application
```

#### 7. PDF Reading Errors
- Ensure PDF files are not password-protected
- Check if PDFs contain readable text (not just images)
- Try converting PDFs to text format first

### Performance Optimization

#### For Large Resume Collections
1. **Reduce batch size**: Set `MAX_FILES = 10` in settings
2. **Increase memory**: Ensure 8GB+ RAM available
3. **Use SSD storage**: Faster file I/O operations
4. **Close other applications**: Free up system resources

#### For Faster Processing
1. **Optimize job description**: Keep it concise but comprehensive
2. **Use smaller PDFs**: Compress large PDF files
3. **Batch processing**: Process resumes in smaller groups

## 📊 Monitoring and Logs

### Log Files Location
- **Main log**: `logs/app.log`
- **Backup logs**: `logs/app.log.1`, `logs/app.log.2`, etc.

### Log Levels
- **INFO**: General application flow
- **ERROR**: Errors and exceptions
- **WARNING**: Potential issues
- **DEBUG**: Detailed debugging info

### Viewing Logs
```bash
# Real-time log monitoring
tail -f logs/app.log

# Search for errors
grep "ERROR" logs/app.log

# View last 100 lines
tail -n 100 logs/app.log
```

## 🔒 Security Considerations

### API Key Security
1. **Never commit API keys** to version control
2. **Use environment variables** instead of hardcoding
3. **Rotate API keys** regularly
4. **Monitor API usage** to prevent quota exhaustion

### File Security
1. **Validate uploaded files** before processing
2. **Limit file sizes** to prevent DoS attacks
3. **Scan for malicious content** if needed
4. **Clean up temporary files** after processing

## 🚀 Deployment Options

### Local Development
```bash
# Development mode with auto-reload
streamlit run app.py --server.runOnSave true
```

### Production Deployment
```bash
# Production mode
streamlit run app.py --server.headless true --server.port 8501
```

### Docker Deployment (Future)
```dockerfile
# Dockerfile example (for future implementation)
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

## 📞 Support and Help

### Getting Help
1. **Check logs**: Use `python view_logs.py --errors`
2. **Verify setup**: Run `python -c "import streamlit; print('Streamlit OK')"`
3. **Test API**: Verify Gemini API key is working
4. **Check dependencies**: Ensure all packages are installed

### Common Commands Reference
```bash
# Check Python version
python --version

# Check installed packages
pip list

# Update packages
pip install --upgrade -r requirements.txt

# Clear cache
pip cache purge

# Check disk space
df -h  # Linux/macOS
dir    # Windows

# Check memory usage
free -h  # Linux
top      # macOS
tasklist # Windows
```

## ✅ Verification Checklist

Before running the application, ensure:

- [ ] Python 3.8+ installed
- [ ] Virtual environment created and activated
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] spaCy model downloaded (`python -m spacy download en_core_web_sm`)
- [ ] Gemini API key obtained and configured
- [ ] Environment variables set (`.env` file or system variables)
- [ ] Required directories created (`logs/`, `data/`)
- [ ] No port conflicts (default: 8501)
- [ ] Sufficient disk space and memory available

## 🎯 Quick Start Summary

```bash
# 1. Setup environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# 2. Install dependencies
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# 3. Configure API key
cp env_example.txt .env
# Edit .env and add your GOOGLE_API_KEY

# 4. Create directories
mkdir logs data/chroma_db

# 5. Run application
streamlit run app.py
```

---

**Need Help?** Check the logs first: `python view_logs.py --errors`

**Last Updated**: August 2024  
**Version**: 1.0.0
