"""
Named Entity Recognition utilities for skill extraction
"""
import spacy
import re
import logging
from typing import List, Dict, Set, Tuple
from config.settings import SPACY_MODEL, SKILL_CATEGORIES, SKILL_ENTITIES

logger = logging.getLogger(__name__)

class SkillExtractor:
    """Handles skill extraction from job descriptions using NER and pattern matching"""
    
    def __init__(self):
        try:
            self.nlp = spacy.load(SPACY_MODEL)
            logger.info(f"Loaded spaCy model: {SPACY_MODEL}")
        except OSError:
            logger.error(f"spaCy model {SPACY_MODEL} not found. Please install it with: python -m spacy download {SPACY_MODEL}")
            raise
        
        self.skill_categories = SKILL_CATEGORIES
        self.skill_entities = SKILL_ENTITIES
        
        # Common skill patterns
        self.skill_patterns = [
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Framework|Library|Tool|Technology|Platform)\b',
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Programming|Scripting)\s+Language\b',
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+Database\b',
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+Cloud\s+Platform\b',
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+Methodology\b',
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+Tool\b',
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+Software\b',
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+System\b'
        ]
        
        # Skill keywords that indicate skill requirements
        self.skill_indicators = [
            "experience with", "proficient in", "knowledge of", "familiarity with",
            "expertise in", "skills in", "proficiency in", "working knowledge of",
            "hands-on experience with", "strong background in", "expert in",
            "skilled in", "competent in", "adept at", "capable of"
        ]
    
    def extract_skills_ner(self, text: str) -> List[str]:
        """
        Extract skills using spaCy NER
        
        Args:
            text: Job description text
            
        Returns:
            List of extracted skills
        """
        doc = self.nlp(text)
        skills = []
        
        for ent in doc.ents:
            # Check if entity is likely a skill
            if self._is_skill_entity(ent):
                skill = ent.text.strip()
                if len(skill) > 2 and skill not in skills:
                    skills.append(skill)
        
        return skills
    
    def extract_skills_patterns(self, text: str) -> List[str]:
        """
        Extract skills using regex patterns
        
        Args:
            text: Job description text
            
        Returns:
            List of extracted skills
        """
        skills = []
        
        for pattern in self.skill_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                skill = match.group().strip()
                if skill not in skills:
                    skills.append(skill)
        
        return skills
    
    def extract_skills_keywords(self, text: str) -> List[str]:
        """
        Extract skills based on skill indicator keywords
        
        Args:
            text: Job description text
            
        Returns:
            List of extracted skills
        """
        skills = []
        lines = text.split('\n')
        
        for line in lines:
            line_lower = line.lower()
            
            for indicator in self.skill_indicators:
                if indicator in line_lower:
                    # Extract text after the indicator
                    start_idx = line_lower.find(indicator) + len(indicator)
                    potential_skill = line[start_idx:].strip()
                    
                    # Clean up the skill text
                    skill = self._clean_skill_text(potential_skill)
                    if skill and skill not in skills:
                        skills.append(skill)
        
        return skills
    
    def extract_skills_from_categories(self, text: str) -> List[str]:
        """
        Extract skills by matching against predefined skill categories
        
        Args:
            text: Job description text
            
        Returns:
            List of extracted skills
        """
        skills = []
        text_lower = text.lower()
        
        for category, skill_list in self.skill_categories.items():
            for skill in skill_list:
                if skill.lower() in text_lower:
                    # Find the exact case in the original text
                    pattern = re.compile(re.escape(skill), re.IGNORECASE)
                    match = pattern.search(text)
                    if match:
                        exact_skill = match.group()
                        if exact_skill not in skills:
                            skills.append(exact_skill)
        
        return skills
    
    def extract_all_skills(self, text: str) -> Dict[str, List[str]]:
        """
        Extract skills using all available methods
        
        Args:
            text: Job description text
            
        Returns:
            Dictionary with method names as keys and skill lists as values
        """
        results = {
            "ner": self.extract_skills_ner(text),
            "patterns": self.extract_skills_patterns(text),
            "keywords": self.extract_skills_keywords(text),
            "categories": self.extract_skills_from_categories(text)
        }
        
        return results
    
    def get_combined_skills(self, text: str) -> List[str]:
        """
        Get combined list of unique skills from all extraction methods
        
        Args:
            text: Job description text
            
        Returns:
            List of unique skills
        """
        all_results = self.extract_all_skills(text)
        combined_skills = []
        
        for method, skills in all_results.items():
            for skill in skills:
                if skill not in combined_skills and self._is_valid_skill(skill):
                    combined_skills.append(skill)
        
        return combined_skills
    
    def categorize_skills(self, skills: List[str]) -> Dict[str, List[str]]:
        """
        Categorize skills into predefined categories
        
        Args:
            skills: List of skills to categorize
            
        Returns:
            Dictionary with category names as keys and skill lists as values
        """
        categorized = {category: [] for category in self.skill_categories.keys()}
        categorized["other"] = []
        
        for skill in skills:
            skill_lower = skill.lower()
            categorized_flag = False
            
            for category, skill_list in self.skill_categories.items():
                if skill_lower in [s.lower() for s in skill_list]:
                    categorized[category].append(skill)
                    categorized_flag = True
                    break
            
            if not categorized_flag:
                categorized["other"].append(skill)
        
        return categorized
    
    def extract_job_requirements(self, text: str) -> Dict[str, any]:
        """
        Extract comprehensive job requirements including skills, experience, education
        
        Args:
            text: Job description text
            
        Returns:
            Dictionary with extracted requirements
        """
        requirements = {
            "skills": self.get_combined_skills(text),
            "experience_years": self._extract_experience_years(text),
            "education_level": self._extract_education_level(text),
            "certifications": self._extract_certifications(text),
            "responsibilities": self._extract_responsibilities(text),
            "preferred_skills": self._extract_preferred_skills(text)
        }
        
        # Categorize skills
        requirements["categorized_skills"] = self.categorize_skills(requirements["skills"])
        
        return requirements
    
    def _is_skill_entity(self, ent) -> bool:
        """Check if a spaCy entity is likely a skill"""
        # Check entity label
        if ent.label_ in ["ORG", "PRODUCT", "GPE"]:
            return True
        
        # Check if entity contains common skill words
        skill_words = ["python", "java", "javascript", "react", "angular", "django", "flask", "aws", "azure"]
        return any(word in ent.text.lower() for word in skill_words)
    
    def _clean_skill_text(self, text: str) -> str:
        """Clean and normalize skill text"""
        # Remove common punctuation and extra words
        text = re.sub(r'[.,;:!?]', '', text)
        text = re.sub(r'\b(and|or|including|such as|like|etc)\b', '', text, flags=re.IGNORECASE)
        text = text.strip()
        
        # Limit length
        if len(text) > 50:
            text = text[:50].strip()
        
        return text
    
    def _extract_experience_years(self, text: str) -> List[str]:
        """Extract experience year requirements"""
        patterns = [
            r'(\d+)\+?\s*years?\s*of?\s*experience',
            r'experience\s*of?\s*(\d+)\+?\s*years?',
            r'(\d+)\+?\s*years?\s*in\s*the\s*field'
        ]
        
        years = []
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                years.append(match.group())
        
        return years
    
    def _extract_education_level(self, text: str) -> List[str]:
        """Extract education level requirements"""
        education_levels = [
            "bachelor's degree", "master's degree", "phd", "doctorate",
            "associate's degree", "high school diploma", "certification"
        ]
        
        found_levels = []
        text_lower = text.lower()
        
        for level in education_levels:
            if level in text_lower:
                found_levels.append(level)
        
        return found_levels
    
    def _extract_certifications(self, text: str) -> List[str]:
        """Extract certification requirements"""
        patterns = [
            r'certification\s+in\s+([A-Za-z\s]+)',
            r'([A-Za-z\s]+)\s+certification',
            r'certified\s+([A-Za-z\s]+)'
        ]
        
        certifications = []
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                cert = match.group(1).strip()
                if cert and len(cert) > 2:
                    certifications.append(cert)
        
        return certifications
    
    def _extract_responsibilities(self, text: str) -> List[str]:
        """Extract job responsibilities"""
        responsibilities = []
        
        # Look for bullet points or numbered lists
        lines = text.split('\n')
        in_responsibilities = False
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if we're entering responsibilities section
            if any(keyword in line.lower() for keyword in ["responsibilities", "duties", "key responsibilities"]):
                in_responsibilities = True
                continue
            
            # Check if we're leaving responsibilities section
            if any(keyword in line.lower() for keyword in ["requirements", "qualifications", "skills"]):
                in_responsibilities = False
                continue
            
            # Extract responsibility items
            if in_responsibilities and (line.startswith('•') or line.startswith('-') or line.startswith('*') or re.match(r'^\d+\.', line)):
                responsibility = line.lstrip('•-*0123456789. ').strip()
                if responsibility:
                    responsibilities.append(responsibility)
        
        return responsibilities
    
    def _extract_preferred_skills(self, text: str) -> List[str]:
        """Extract preferred or nice-to-have skills"""
        preferred_skills = []
        
        # Look for preferred skills sections
        preferred_patterns = [
            r'preferred\s+skills?[:\s]*([^.]*)',
            r'nice\s+to\s+have[:\s]*([^.]*)',
            r'bonus\s+points?[:\s]*([^.]*)',
            r'would\s+be\s+great[:\s]*([^.]*)'
        ]
        
        for pattern in preferred_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                preferred_text = match.group(1).strip()
                if preferred_text:
                    # Extract skills from preferred text
                    skills = self.get_combined_skills(preferred_text)
                    preferred_skills.extend(skills)
        
        return list(set(preferred_skills))  # Remove duplicates
    
    def _is_valid_skill(self, skill: str) -> bool:
        """Check if the extracted text is actually a valid skill"""
        if not skill or len(skill) < 2:
            return False
        
        skill_lower = skill.lower().strip()
        
        # Define invalid skill patterns
        invalid_patterns = [
            # Educational institutions
            r'\b(college|university|institute|school)\b',
            # Common words that are not skills
            r'\b(overview|description|summary|introduction|we are|looking for)\b',
            r'\b(enthusiastic|passionate|motivated|dedicated|experienced)\b',
            r'\b(candidate|person|individual|professional|developer)\b',
            r'\b(position|role|job|opportunity|career)\b',
            r'\b(requirements|qualifications|responsibilities|duties)\b',
            # Geographic locations
            r'\b(india|usa|california|new york|bangalore|mumbai)\b',
            # Time-related terms
            r'\b(years?|months?|weeks?|days?)\b',
            # Project/company names that are too specific
            r'\b.*\s+(industries|pvt|ltd|inc|corp|company)\b',
            # Generic phrases
            r'\b(arts & science|detection system|management system)\b',
            # General competencies that are too broad
            r'\b(communication|english|spanish|french|german|chinese|japanese)\b',
            r'\b(leadership|teamwork|problem solving|critical thinking)\b',
            r'\b(creativity|adaptability|time management|project management)\b',
            r'\b(mentoring|presentation|negotiation|conflict resolution)\b',
            r'\b(emotional intelligence|customer service|sales|marketing)\b',
            r'\b(business analysis|strategic planning|decision making)\b',
            r'\b(organization|planning|coordination|collaboration)\b',
            r'\b(initiative|self-motivated|detail-oriented|results-driven)\b',
            r'\b(analytical|logical|creative|innovative|proactive)\b',
            r'\b(reliable|dependable|flexible|adaptable|efficient)\b',
            # Generic business terms
            r'\b(management|administration|coordination|supervision)\b',
            r'\b(planning|organizing|directing|controlling)\b',
            r'\b(analysis|research|investigation|evaluation)\b',
            r'\b(development|implementation|execution|delivery)\b',
            r'\b(improvement|optimization|enhancement|refinement)\b',
            # Common resume buzzwords
            r'\b(dynamic|innovative|strategic|tactical|operational)\b',
            r'\b(comprehensive|extensive|thorough|detailed|complete)\b',
            r'\b(effective|efficient|productive|successful|outstanding)\b',
            r'\b(proven|demonstrated|established|recognized|awarded)\b',
            # Generic action words
            r'\b(managed|led|developed|implemented|created)\b',
            r'\b(designed|built|maintained|administered|configured)\b',
            r'\b(deployed|integrated|optimized|streamlined|automated)\b',
            # Single words that are too generic
            r'^\b(work|job|role|task|duty|function|activity)\b$',
            r'^\b(process|procedure|method|technique|approach)\b$',
            r'^\b(system|tool|platform|service|application)\b$',
            r'^\b(technology|solution|product|service|application)\b$',
            r'^\b(development|production|operation|maintenance)\b$',
            r'^\b(analysis|testing|monitoring|support|training)\b$'
        ]
        
        # Check against invalid patterns
        for pattern in invalid_patterns:
            if re.search(pattern, skill_lower):
                return False
        
        # Check if it's too long (likely a sentence, not a skill)
        if len(skill) > 30:
            return False
        
        # Check if it contains too many common words
        common_words = ['the', 'and', 'or', 'in', 'on', 'at', 'to', 'for', 'with', 'of', 'a', 'an']
        words = skill_lower.split()
        common_word_count = sum(1 for word in words if word in common_words)
        if common_word_count > len(words) // 2:  # More than half are common words
            return False
        
        # Check if it's in our known skill categories (technical skills only)
        technical_categories = [
            'programming_languages', 'frameworks_libraries', 'databases', 
            'cloud_platforms', 'devops_tools', 'testing', 'ai_ml', 
            'web_technologies', 'mobile_development', 'data_engineering',
            'security', 'blockchain', 'operating_systems', 'networking'
        ]
        
        for category in technical_categories:
            if category in self.skill_categories:
                skill_list = self.skill_categories[category]
                if skill_lower in [s.lower() for s in skill_list]:
                    return True
        
        # Additional technical skill patterns (more specific)
        technical_patterns = [
            # Programming languages
            r'\b(python|java|javascript|typescript|html|css|sql|php|ruby|scala|r|matlab|perl|bash|powershell|go|rust|swift|kotlin|dart|elixir|clojure|haskell|f#|vb\.net|assembly|cobol|fortran)\b',
            # Frameworks and libraries
            r'\b(django|flask|fastapi|spring|react|angular|vue|next\.js|nuxt\.js|svelte|ember|backbone|jquery|bootstrap|tailwind|material-ui|ant design|chakra|styled-components|redux|mobx|vuex|graphql|apollo|prisma|sequelize|hibernate|jpa|mybatis|sqlalchemy|pandas|numpy|scikit-learn|tensorflow|pytorch|keras|matplotlib|seaborn|plotly|d3\.js|chart\.js|lodash|moment\.js|axios|socket\.io)\b',
            # Databases
            r'\b(mysql|postgresql|mongodb|redis|elasticsearch|cassandra|dynamodb|firebase|supabase|sqlite|oracle|sql server|db2|mariadb|neo4j|influxdb|timescaledb|cockroachdb|scylladb|couchdb|couchbase|memcached)\b',
            # Cloud platforms
            r'\b(aws|amazon web services|azure|google cloud|gcp|docker|kubernetes|terraform|ansible|chef|puppet|jenkins|gitlab ci|github actions|circleci|travis ci|teamcity|bamboo|spinnaker|argocd|helm|ec2|s3|lambda|ecs|eks|rds|cloudfront|route53|vpc|iam|cloudformation|cloudwatch|sns|sqs|api gateway|azure functions|azure app service|azure sql|azure cosmos db|google compute engine|google cloud storage|google cloud functions|google kubernetes engine|google bigquery|google pub/sub)\b',
            # DevOps tools
            r'\b(git|github|gitlab|bitbucket|svn|sonarqube|nexus|artifactory|prometheus|grafana|elk stack|elasticsearch|logstash|kibana|splunk|datadog|new relic|appdynamics|nagios|zabbix|pagerduty|opsgenie)\b',
            # Testing tools
            r'\b(junit|testng|pytest|jest|mocha|chai|cypress|selenium|playwright|appium|postman|insomnia|rest assured|cucumber|behave|robot framework|jmeter|gatling|k6|artillery)\b',
            # AI/ML
            r'\b(machine learning|artificial intelligence|deep learning|neural networks|opencv|nltk|spacy|gensim|transformers|hugging face|bert|gpt|cnn|rnn|lstm|gru|reinforcement learning|computer vision|natural language processing|nlp|data science|statistics|probability|linear algebra|calculus|optimization|feature engineering|model deployment|mlops)\b',
            # Web technologies
            r'\b(html5|css3|webpack|babel|eslint|prettier|sass|less|stylus|postcss|web components|progressive web apps|pwa|service workers|web assembly|wasm|webgl|three\.js|websockets|server-sent events|local storage|session storage|cookies|cors|oauth|jwt|openid connect|ssl|tls|http|https|rest|soap|gRPC|microservices|swagger|openapi)\b',
            # Mobile development
            r'\b(react native|flutter|xamarin|ionic|cordova|phonegap|objective-c|xcode|android studio|app store|google play|mobile testing|mobile automation|push notifications|in-app purchases|mobile analytics|crashlytics|firebase analytics|mobile security)\b',
            # Data engineering
            r'\b(apache spark|apache kafka|apache hadoop|apache flink|apache beam|apache airflow|apache nifi|apache storm|apache druid|apache superset|databricks|snowflake|bigquery|redshift|dbt|fivetran|airbyte|data pipelines|etl|elt|data warehousing|data lakes|data mesh|data governance|data quality|data lineage|metadata management)\b',
            # Security
            r'\b(cybersecurity|network security|application security|web security|penetration testing|vulnerability assessment|security auditing|owasp|authentication|authorization|encryption|hashing|vpn|firewall|ids|ips|siem|soc|incident response|threat hunting|malware analysis|forensics|compliance|gdpr|hipaa|sox|pci dss)\b',
            # Blockchain
            r'\b(bitcoin|ethereum|solidity|smart contracts|defi|nft|web3|metamask|hardhat|truffle|ganache|ipfs|hyperledger|corda|blockchain development|cryptocurrency|tokenomics|consensus algorithms)\b',
            # Operating systems
            r'\b(linux|ubuntu|centos|red hat|debian|windows|macos|unix|virtualization|vmware|virtualbox|hyper-v)\b',
            # Networking
            r'\b(tcp/ip|dns|dhcp|cdn|api gateway|service mesh|istio|linkerd|routing|switching|wireless|bluetooth|wifi)\b'
        ]
        
        for pattern in technical_patterns:
            if re.search(pattern, skill_lower):
                return True
        
        # If it's a short technical-looking term (1-3 words), keep it
        words = skill_lower.split()
        if len(words) <= 3 and len(skill) <= 25:
            # Check if it contains technical indicators
            technical_indicators = [
                'api', 'sdk', 'sdk', 'framework', 'library', 'tool', 'platform', 'engine',
                'server', 'client', 'database', 'cache', 'queue', 'stream', 'batch',
                'real-time', 'distributed', 'microservice', 'container', 'orchestration',
                'monitoring', 'logging', 'alerting', 'deployment', 'ci/cd', 'pipeline',
                'automation', 'scripting', 'programming', 'development', 'testing',
                'debugging', 'profiling', 'optimization', 'scalability', 'performance',
                'security', 'authentication', 'authorization', 'encryption', 'hashing'
            ]
            
            for indicator in technical_indicators:
                if indicator in skill_lower:
                    return True
        
        return False

    def extract_skills_from_text(self, text: str) -> List[str]:
        """
        Extract skills from text using multiple methods
        
        Args:
            text: Text to extract skills from
            
        Returns:
            List of extracted skills
        """
        skills = []
        
        # Method 1: Extract from predefined skill categories
        predefined_skills = self._extract_predefined_skills(text)
        skills.extend(predefined_skills)
        
        # Method 2: Extract using spaCy NER
        spacy_skills = self._extract_spacy_skills(text)
        skills.extend(spacy_skills)
        
        # Method 3: Extract using regex patterns
        regex_skills = self._extract_regex_skills(text)
        skills.extend(regex_skills)
        
        # Method 4: Extract using keyword matching
        keyword_skills = self._extract_keyword_skills(text)
        skills.extend(keyword_skills)
        
        # Clean and deduplicate skills
        cleaned_skills = self._clean_and_deduplicate_skills(skills)
        
        return cleaned_skills
    
    def _extract_predefined_skills(self, text: str) -> List[str]:
        """Extract skills using predefined skill categories"""
        text_lower = text.lower()
        found_skills = []
        
        for category, skill_list in self.skill_categories.items():
            for skill in skill_list:
                # Check for exact match or word boundary match
                skill_lower = skill.lower()
                if skill_lower in text_lower:
                    # Check if it's a standalone word or part of a larger word
                    import re
                    pattern = r'\b' + re.escape(skill_lower) + r'\b'
                    if re.search(pattern, text_lower):
                        found_skills.append(skill)
        
        return found_skills
    
    def _extract_spacy_skills(self, text: str) -> List[str]:
        """Extract skills using spaCy NER"""
        doc = self.nlp(text)
        skills = []
        
        # Extract named entities that might be skills
        for ent in doc.ents:
            if ent.label_ in self.skill_entities:
                skill = ent.text.strip()
                if self._is_valid_skill(skill):
                    skills.append(skill)
        
        # Extract noun phrases that might be skills
        for chunk in doc.noun_chunks:
            skill = chunk.text.strip()
            if self._is_valid_skill(skill):
                skills.append(skill)
        
        return skills
    
    def _extract_regex_skills(self, text: str) -> List[str]:
        """Extract skills using regex patterns"""
        skills = []
        
        # Pattern for common skill formats
        patterns = [
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Framework|Library|Tool|Technology|Platform|Language)\b',
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Testing|Development|Programming|Design)\b',
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Cloud|Database|Server|Client)\b',
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Management|Analysis|Engineering|Architecture)\b',
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Security|Networking|DevOps|Data)\b'
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                skill = match.group().strip()
                if self._is_valid_skill(skill):
                    skills.append(skill)
        
        return skills
    
    def _extract_keyword_skills(self, text: str) -> List[str]:
        """Extract skills using keyword matching"""
        skills = []
        text_lower = text.lower()
        
        # Common skill keywords
        skill_keywords = [
            'experience with', 'proficient in', 'skilled in', 'expertise in',
            'knowledge of', 'familiar with', 'worked with', 'developed using',
            'implemented', 'designed', 'built', 'created', 'maintained',
            'administered', 'configured', 'deployed', 'integrated', 'optimized'
        ]
        
        for keyword in skill_keywords:
            if keyword in text_lower:
                # Extract text after the keyword
                start_idx = text_lower.find(keyword) + len(keyword)
                end_idx = text.find('.', start_idx)
                if end_idx == -1:
                    end_idx = text.find(',', start_idx)
                if end_idx == -1:
                    end_idx = text.find(';', start_idx)
                if end_idx == -1:
                    end_idx = len(text)
                
                skill_text = text[start_idx:end_idx].strip()
                # Split by common delimiters and extract potential skills
                potential_skills = re.split(r'[,;]', skill_text)
                for potential_skill in potential_skills:
                    skill = potential_skill.strip()
                    if self._is_valid_skill(skill):
                        skills.append(skill)
        
        return skills
    
    def _clean_and_deduplicate_skills(self, skills: List[str]) -> List[str]:
        """Clean and deduplicate skills"""
        cleaned_skills = []
        seen_skills = set()
        
        for skill in skills:
            # Clean the skill
            cleaned_skill = skill.strip()
            cleaned_skill = re.sub(r'\s+', ' ', cleaned_skill)  # Normalize whitespace
            
            # Convert to lowercase for comparison
            skill_lower = cleaned_skill.lower()
            
            # Skip if already seen or invalid
            if skill_lower in seen_skills or not self._is_valid_skill(cleaned_skill):
                continue
            
            seen_skills.add(skill_lower)
            cleaned_skills.append(cleaned_skill)
        
        return cleaned_skills
