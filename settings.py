"""
Application settings and configuration
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Gemini API Configuration
GEMINI_API_KEY = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = "gemini-2.0-flash"
EMBEDDING_MODEL = "embedding-001"

# Chroma DB Configuration
CHROMA_DB_PATH = "data/chroma_db_new"
COLLECTION_NAME = "resumes"
EMBEDDING_DIMENSION = 768

# NER Configuration
SPACY_MODEL = "en_core_web_sm"
SKILL_ENTITIES = ["SKILL", "TECHNOLOGY", "PROGRAMMING_LANGUAGE", "FRAMEWORK", "TOOL"]

# PDF Processing
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
SUPPORTED_FORMATS = [".pdf"]
MAX_FILES = 20

# Matching Configuration
TOP_K_RESULTS = 10
SIMILARITY_THRESHOLD = 0.2  # Lowered from 0.7 to 0.2 for more inclusive matching
MIN_MATCH_SCORE = 0.1  # Lowered from 0.3 to 0.1

# UI Configuration
PAGE_TITLE = "AI-Powered Resume Builder"
PAGE_ICON = "📄"
LAYOUT = "wide"

# LangGraph Configuration
MAX_WORKFLOW_STEPS = 50
WORKFLOW_TIMEOUT = 300  # 5 minutes

# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FILE = "logs/app.log"
LOG_MAX_SIZE = 10 * 1024 * 1024  # 10MB
LOG_BACKUP_COUNT = 5
LOG_ENABLE_CONSOLE = True
LOG_ENABLE_FILE = True

# Skill Categories for Analysis (Technical Skills Only)
SKILL_CATEGORIES = {
    "programming_languages": [
        "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust", "swift", "kotlin", 
        "php", "ruby", "scala", "r", "matlab", "perl", "bash", "powershell", "sql", "html", "css",
        "dart", "elixir", "clojure", "haskell", "f#", "vb.net", "assembly", "cobol", "fortran"
    ],
    "frameworks_libraries": [
        "django", "flask", "fastapi", "spring", "spring boot", "express", "react", "angular", "vue", 
        "next.js", "nuxt.js", "svelte", "ember", "backbone", "jquery", "bootstrap", "tailwind css",
        "material-ui", "ant design", "chakra ui", "styled-components", "redux", "mobx", "vuex",
        "graphql", "apollo", "prisma", "sequelize", "hibernate", "jpa", "mybatis", "sqlalchemy",
        "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "keras", "matplotlib", "seaborn",
        "plotly", "d3.js", "chart.js", "lodash", "moment.js", "axios", "fetch", "socket.io"
    ],
    "databases": [
        "mysql", "postgresql", "mongodb", "redis", "elasticsearch", "cassandra", "dynamodb", 
        "firebase", "supabase", "sqlite", "oracle", "sql server", "db2", "mariadb", "neo4j",
        "influxdb", "timescaledb", "cockroachdb", "scylladb", "couchdb", "couchbase", "memcached"
    ],
    "cloud_platforms": [
        "aws", "amazon web services", "azure", "google cloud", "gcp", "docker", "kubernetes", 
        "terraform", "ansible", "chef", "puppet", "jenkins", "gitlab ci", "github actions",
        "circleci", "travis ci", "teamcity", "bamboo", "spinnaker", "argocd", "helm",
        "ec2", "s3", "lambda", "ecs", "eks", "rds", "dynamodb", "cloudfront", "route53",
        "vpc", "iam", "cloudformation", "cloudwatch", "sns", "sqs", "api gateway",
        "azure functions", "azure app service", "azure sql", "azure cosmos db",
        "google compute engine", "google cloud storage", "google cloud functions",
        "google kubernetes engine", "google bigquery", "google pub/sub"
    ],
    "devops_tools": [
        "git", "github", "gitlab", "bitbucket", "svn", "jenkins", "gitlab ci", "github actions",
        "circleci", "travis ci", "teamcity", "bamboo", "sonarqube", "nexus", "artifactory",
        "prometheus", "grafana", "elk stack", "elasticsearch", "logstash", "kibana",
        "splunk", "datadog", "new relic", "appdynamics", "nagios", "zabbix", "monitoring",
        "logging", "alerting", "incident management", "pagerduty", "opsgenie"
    ],
    "testing": [
        "unit testing", "integration testing", "end-to-end testing", "ui testing", "api testing",
        "junit", "testng", "pytest", "jest", "mocha", "chai", "cypress", "selenium", "playwright",
        "appium", "postman", "insomnia", "rest assured", "cucumber", "behave", "robot framework",
        "test automation", "tdd", "bdd", "atdd", "performance testing", "load testing",
        "jmeter", "gatling", "k6", "artillery", "security testing", "penetration testing"
    ],
    "ai_ml": [
        "machine learning", "artificial intelligence", "deep learning", "neural networks",
        "tensorflow", "pytorch", "keras", "scikit-learn", "pandas", "numpy", "matplotlib",
        "seaborn", "plotly", "jupyter", "colab", "opencv", "nltk", "spacy", "gensim",
        "transformers", "hugging face", "bert", "gpt", "cnn", "rnn", "lstm", "gru",
        "reinforcement learning", "computer vision", "natural language processing", "nlp",
        "data science", "data analysis", "statistics", "probability", "linear algebra",
        "calculus", "optimization", "feature engineering", "model deployment", "mlops"
    ],
    "web_technologies": [
        "html5", "css3", "javascript", "typescript", "webpack", "babel", "eslint", "prettier",
        "sass", "less", "stylus", "postcss", "web components", "progressive web apps", "pwa",
        "service workers", "web assembly", "wasm", "webgl", "three.js", "websockets",
        "server-sent events", "local storage", "session storage", "cookies", "cors",
        "oauth", "jwt", "openid connect", "ssl", "tls", "http", "https", "rest", "soap",
        "graphql", "gRPC", "microservices", "api design", "swagger", "openapi"
    ],
    "mobile_development": [
        "react native", "flutter", "xamarin", "ionic", "cordova", "phonegap", "swift",
        "kotlin", "java", "objective-c", "xcode", "android studio", "app store", "google play",
        "mobile testing", "appium", "mobile automation", "push notifications", "in-app purchases",
        "mobile analytics", "crashlytics", "firebase analytics", "mobile security"
    ],
    "data_engineering": [
        "apache spark", "apache kafka", "apache hadoop", "apache flink", "apache beam",
        "apache airflow", "apache nifi", "apache storm", "apache druid", "apache superset",
        "databricks", "snowflake", "bigquery", "redshift", "dbt", "fivetran", "airbyte",
        "data pipelines", "etl", "elt", "data warehousing", "data lakes", "data mesh",
        "data governance", "data quality", "data lineage", "metadata management"
    ],
    "security": [
        "cybersecurity", "network security", "application security", "web security",
        "penetration testing", "vulnerability assessment", "security auditing", "owasp",
        "authentication", "authorization", "encryption", "hashing", "ssl", "tls", "vpn",
        "firewall", "ids", "ips", "siem", "soc", "incident response", "threat hunting",
        "malware analysis", "forensics", "compliance", "gdpr", "hipaa", "sox", "pci dss"
    ],
    "blockchain": [
        "bitcoin", "ethereum", "solidity", "smart contracts", "defi", "nft", "web3",
        "metamask", "hardhat", "truffle", "ganache", "ipfs", "hyperledger", "corda",
        "blockchain development", "cryptocurrency", "tokenomics", "consensus algorithms"
    ],
    "operating_systems": [
        "linux", "ubuntu", "centos", "red hat", "debian", "windows", "macos", "unix",
        "docker", "kubernetes", "virtualization", "vmware", "virtualbox", "hyper-v"
    ],
    "networking": [
        "tcp/ip", "http", "https", "dns", "dhcp", "vpn", "firewall", "load balancer",
        "cdn", "api gateway", "microservices", "service mesh", "istio", "linkerd",
        "network security", "routing", "switching", "wireless", "bluetooth", "wifi"
    ]
}

# Soft Skills (Optional - not used in main technical skill extraction)
SOFT_SKILLS = [
    "leadership", "communication", "teamwork", "problem solving", "critical thinking",
    "creativity", "adaptability", "time management", "project management", "mentoring",
    "presentation skills", "negotiation", "conflict resolution", "emotional intelligence",
    "customer service", "sales", "marketing", "business analysis", "strategic planning"
]

# Business Tools (Optional - not used in main technical skill extraction)
BUSINESS_TOOLS = [
    "excel", "powerpoint", "word", "outlook", "sharepoint", "teams", "zoom", "slack",
    "salesforce", "hubspot", "zendesk", "intercom", "stripe", "paypal", "quickbooks",
    "tableau", "power bi", "looker", "qlik", "sap", "oracle", "microsoft dynamics",
    "adobe creative suite", "figma", "sketch", "invision", "framer", "webflow"
]

# Resume Sections for Analysis
RESUME_SECTIONS = [
    "skills",
    "experience", 
    "education",
    "projects",
    "certifications",
    "languages"
]

# Job Description Keywords
JOB_KEYWORDS = [
    "requirements",
    "qualifications", 
    "skills",
    "experience",
    "responsibilities",
    "duties",
    "preferred",
    "nice to have"
]
