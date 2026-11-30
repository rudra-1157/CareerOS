import logging
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from app.models.company import Company
from app.models.job import JobListing, JobSkillRequirement, JobApplication
from app.models.user import User, StudentProfile, FacultyProfile, AdminProfile, Role
from app.models.skill import Skill, StudentSkill
from app.models.project import Project
from app.models.coding import CodingSubmission
from app.models.resume import Resume, ResumeAnalysis
from app.models.github import GithubProfile
from app.models.roadmap import RoadmapTask
from app.models.chat import ChatSession, ChatMessage
from app.services.auth_service import get_password_hash

logger = logging.getLogger(__name__)

SAMPLE_COMPANIES = [
    {
        "name": "NeuralEdge Technologies",
        "industry": "Artificial Intelligence & Robotics",
        "domain": "AI / ML",
        "description": "Pioneering deep learning solutions, autonomous systems, and generative AI platforms for next-generation automation.",
        "website": "https://neuraledge.example.com",
        "logo_emoji": "🧠",
        "headquarters": "Bengaluru, India",
    },
    {
        "name": "CloudScale Systems",
        "industry": "Cloud Infrastructure & DevOps",
        "domain": "Cloud & DevOps",
        "description": "Building hyper-scale Kubernetes automation and multi-cloud reliability engineering tooling for enterprise platforms.",
        "website": "https://cloudscale.example.com",
        "logo_emoji": "☁️",
        "headquarters": "Hyderabad, India",
    },
    {
        "name": "Apex Fintech Solutions",
        "industry": "Financial Technology & Trading",
        "domain": "Backend Engineering",
        "description": "High-throughput algorithmic transaction processing, secure payment rails, and distributed ledger systems.",
        "website": "https://apexfintech.example.com",
        "logo_emoji": "💳",
        "headquarters": "Mumbai, India",
    },
    {
        "name": "PixelCraft Interactive",
        "industry": "Digital Experience & Product Design",
        "domain": "UI/UX & Product Design",
        "description": "Award-winning product studio crafting immersive user interfaces, design systems, and web applications.",
        "website": "https://pixelcraft.example.com",
        "logo_emoji": "🎨",
        "headquarters": "Pune, India",
    },
    {
        "name": "DataSphere Analytics",
        "industry": "Big Data & Business Intelligence",
        "domain": "Data Science & Analytics",
        "description": "End-to-end data pipelines, real-time analytics engines, and predictive intelligence dashboards.",
        "website": "https://datasphere.example.com",
        "logo_emoji": "📊",
        "headquarters": "Gurugram, India",
    },
    {
        "name": "CyberShield Defense",
        "industry": "Cybersecurity & InfoSec",
        "domain": "Cybersecurity",
        "description": "Defending global digital infrastructure with offensive security testing, SIEM operations, and automated threat mitigation.",
        "website": "https://cybershield.example.com",
        "logo_emoji": "🛡️",
        "headquarters": "Bengaluru, India",
    },
    {
        "name": "SwiftWave Mobility",
        "industry": "Mobile & Edge Computing",
        "domain": "Mobile App Development",
        "description": "Developing cross-platform mobile apps, offline-first architectures, and connected mobility software.",
        "website": "https://swiftwave.example.com",
        "logo_emoji": "📱",
        "headquarters": "Chennai, India",
    },
    {
        "name": "StackNova Labs",
        "industry": "Software Engineering & SaaS",
        "domain": "Full Stack Web Development",
        "description": "Building modern B2B SaaS platforms powered by React, FastAPI, micro-frontends, and real-time collaboration engines.",
        "website": "https://stacknova.example.com",
        "logo_emoji": "⚡",
        "headquarters": "Bengaluru, India",
    },
    {
        "name": "SiliconSense IoT",
        "industry": "Embedded Systems & Hardware",
        "domain": "Embedded Systems & IoT",
        "description": "Smart IoT sensor networks, firmware engineering, and low-power edge compute architectures.",
        "website": "https://siliconsense.example.com",
        "logo_emoji": "📟",
        "headquarters": "Hyderabad, India",
    },
    {
        "name": "FrontendForge Studio",
        "industry": "Web Technologies",
        "domain": "Frontend Engineering",
        "description": "High-performance web architecture, WebGL visualizations, and reactive component libraries.",
        "website": "https://frontendforge.example.com",
        "logo_emoji": "💻",
        "headquarters": "Noida, India",
    },
    {
        "name": "OmniHealth AI",
        "industry": "Healthcare AI & Diagnostics",
        "domain": "AI / ML",
        "description": "Clinical NLP, medical image segmentation, and intelligent triage assistant systems.",
        "website": "https://omnihealth.example.com",
        "logo_emoji": "🏥",
        "headquarters": "Bengaluru, India",
    },
    {
        "name": "Veloce Commerce",
        "industry": "E-Commerce & Logistics",
        "domain": "Full Stack Web Development",
        "description": "Next-generation quick commerce checkout flows, distributed inventory management, and rider routing engines.",
        "website": "https://veloce.example.com",
        "logo_emoji": "🚀",
        "headquarters": "Mumbai, India",
    },
    {
        "name": "AeroDynamics IoT",
        "industry": "Aerospace & Industrial IoT",
        "domain": "Embedded Systems & IoT",
        "description": "Telemetry streaming systems, RTOS embedded firmware, and ruggedized edge device protocols.",
        "website": "https://aerodynamics.example.com",
        "logo_emoji": "🛰️",
        "headquarters": "Bengaluru, India",
    },
    {
        "name": "Sentinel Cloud Security",
        "industry": "Cloud Security Posture",
        "domain": "Cloud & DevOps",
        "description": "Automated DevSecOps pipelines, identity federation, zero-trust cloud network virtualization.",
        "website": "https://sentinelsec.example.com",
        "logo_emoji": "🔒",
        "headquarters": "Hyderabad, India",
    },
    {
        "name": "QuantLeap Capital",
        "industry": "Quantitative Finance & Analytics",
        "domain": "Data Science & Analytics",
        "description": "Statistical arbitrage algorithms, low-latency market micro-structure analysis, and risk modeling.",
        "website": "https://quantleap.example.com",
        "logo_emoji": "📈",
        "headquarters": "Mumbai, India",
    }
]

SAMPLE_JOBS = [
    # 1. AI / ML
    {
        "company_name": "NeuralEdge Technologies",
        "title": "Junior Machine Learning Engineer",
        "domain": "AI / ML",
        "employment_type": "Full-Time",
        "work_arrangement": "Hybrid",
        "location": "Bengaluru, India",
        "education_requirement": "B.Tech / B.E. in Computer Science, Data Science, or related STEM field",
        "experience_requirement": "0-2 years",
        "openings": 3,
        "description": "Join our AI research and deployment squad building scalable inference pipelines for vision and transformer models.",
        "responsibilities": "Develop PyTorch training scripts, optimize ONNX runtime models, evaluate model drift, and containerize inference services.",
        "mandatory_skills": ["Python", "PyTorch", "Machine Learning"],
        "optional_skills": ["Docker", "FastAPI", "Computer Vision"]
    },
    {
        "company_name": "NeuralEdge Technologies",
        "title": "Generative AI Research Intern",
        "domain": "AI / ML",
        "employment_type": "Internship",
        "work_arrangement": "Remote",
        "location": "Remote",
        "education_requirement": "Pursuing B.Tech / M.Tech in CS, AI, or Math",
        "experience_requirement": "Fresher / Student",
        "openings": 2,
        "description": "Explore retrieval-augmented generation (RAG), prompt engineering techniques, and LLM fine-tuning pipelines.",
        "responsibilities": "Implement vector database indexing, benchmark embedding models, and build demo interactive agents.",
        "mandatory_skills": ["Python", "Natural Language Processing"],
        "optional_skills": ["LangChain", "Vector Databases", "Hugging Face"]
    },
    {
        "company_name": "OmniHealth AI",
        "title": "Computer Vision Engineer",
        "domain": "AI / ML",
        "employment_type": "Full-Time",
        "work_arrangement": "On-Site",
        "location": "Bengaluru, India",
        "education_requirement": "B.Tech / M.Tech in Computer Science / Electrical",
        "experience_requirement": "1-3 years",
        "openings": 2,
        "description": "Build high-accuracy diagnostic image segmentation and feature extraction models for clinical medical imaging.",
        "responsibilities": "Design CNN and Vision Transformer architectures, implement data augmentation pipelines, and document clinical validation metrics.",
        "mandatory_skills": ["Python", "TensorFlow", "Computer Vision"],
        "optional_skills": ["OpenCV", "PyTorch", "Image Processing"]
    },
    {
        "company_name": "OmniHealth AI",
        "title": "AI Platform Developer Intern",
        "domain": "AI / ML",
        "employment_type": "Internship",
        "work_arrangement": "Hybrid",
        "location": "Bengaluru, India",
        "education_requirement": "B.Tech pre-final / final year student",
        "experience_requirement": "Fresher",
        "openings": 4,
        "description": "Assist our infrastructure engineers in maintaining ML experiment tracking pipelines and dataset versioning.",
        "responsibilities": "Maintain MLflow registries, write data preprocessing scripts, and create automated unit tests for model training hooks.",
        "mandatory_skills": ["Python", "Git"],
        "optional_skills": ["Pandas", "Docker", "MLflow"]
    },

    # 2. Data Science & Analytics
    {
        "company_name": "DataSphere Analytics",
        "title": "Data Analyst Trainee",
        "domain": "Data Science & Analytics",
        "employment_type": "Full-Time",
        "work_arrangement": "Hybrid",
        "location": "Gurugram, India",
        "education_requirement": "B.Tech, B.Sc Statistics/Math, or BCA",
        "experience_requirement": "0-1 years",
        "openings": 5,
        "description": "Transform complex business telemetry into actionable intelligence, interactive dashboards, and KPI tracking models.",
        "responsibilities": "Author SQL aggregations, build executive dashboards in PowerBI/Tableau, and perform root-cause metric anomaly detection.",
        "mandatory_skills": ["SQL", "Python", "Data Analysis"],
        "optional_skills": ["Power BI", "Tableau", "Excel"]
    },
    {
        "company_name": "DataSphere Analytics",
        "title": "Data Science Intern",
        "domain": "Data Science & Analytics",
        "employment_type": "Internship",
        "work_arrangement": "Remote",
        "location": "Remote",
        "education_requirement": "Enrolled in B.Tech/BS in Computer Science or Data Science",
        "experience_requirement": "Fresher",
        "openings": 3,
        "description": "Work on predictive modeling, customer churn propensity scoring, and statistical hypothesis testing.",
        "responsibilities": "Clean structured datasets, perform exploratory data analysis (EDA), and train baseline regression/classification models.",
        "mandatory_skills": ["Python", "Pandas", "Scikit-Learn"],
        "optional_skills": ["NumPy", "Matplotlib", "Seaborn"]
    },
    {
        "company_name": "QuantLeap Capital",
        "title": "Quantitative Research Analyst",
        "domain": "Data Science & Analytics",
        "employment_type": "Full-Time",
        "work_arrangement": "On-Site",
        "location": "Mumbai, India",
        "education_requirement": "B.Tech/M.Sc from premier engineering/math institutions",
        "experience_requirement": "0-2 years",
        "openings": 2,
        "description": "Analyze market microstructure, backtest quantitative equity strategies, and build statistical risk attribution systems.",
        "responsibilities": "Write vectorized backtesters in Python/NumPy, compute Sharpe and VaR metrics, and clean tick-level orderbook data.",
        "mandatory_skills": ["Python", "Statistics", "SQL"],
        "optional_skills": ["R", "Time Series Analysis", "C++"]
    },
    {
        "company_name": "QuantLeap Capital",
        "title": "Data Engineering Intern",
        "domain": "Data Science & Analytics",
        "employment_type": "Internship",
        "work_arrangement": "Hybrid",
        "location": "Mumbai, India",
        "education_requirement": "B.Tech in CS/IT",
        "experience_requirement": "Fresher",
        "openings": 2,
        "description": "Design ETL pipelines for high-velocity financial market feeds and company earnings reports.",
        "responsibilities": "Write ingestion workers in Python/SQL, manage database schemas, and optimize query indexing.",
        "mandatory_skills": ["SQL", "Python"],
        "optional_skills": ["PostgreSQL", "Apache Spark", "Airflow"]
    },

    # 3. Full Stack Web Development
    {
        "company_name": "StackNova Labs",
        "title": "Full Stack Software Engineer",
        "domain": "Full Stack Web Development",
        "employment_type": "Full-Time",
        "work_arrangement": "Hybrid",
        "location": "Bengaluru, India",
        "education_requirement": "B.Tech/B.E. in Computer Science or related",
        "experience_requirement": "1-3 years",
        "openings": 4,
        "description": "Build modern responsive cloud applications with clean TypeScript/React interfaces and resilient FastAPI/Node backend microservices.",
        "responsibilities": "Architect REST and GraphQL APIs, craft responsive React components, write integration tests, and manage CI/CD builds.",
        "mandatory_skills": ["JavaScript", "React", "Node.js", "SQL"],
        "optional_skills": ["TypeScript", "Docker", "PostgreSQL", "Tailwind CSS"]
    },
    {
        "company_name": "StackNova Labs",
        "title": "Junior Full Stack Developer",
        "domain": "Full Stack Web Development",
        "employment_type": "Full-Time",
        "work_arrangement": "Remote",
        "location": "Remote",
        "education_requirement": "B.Tech/BCA/MCA in CS or equivalent experience",
        "experience_requirement": "0-1 years",
        "openings": 3,
        "description": "Develop client portals and admin dashboards with interactive charts, auth flows, and state management.",
        "responsibilities": "Implement frontend pages in React, connect backend endpoints in Express/FastAPI, and resolve bug reports.",
        "mandatory_skills": ["JavaScript", "React", "HTML/CSS"],
        "optional_skills": ["Python", "FastAPI", "MongoDB"]
    },
    {
        "company_name": "Veloce Commerce",
        "title": "Full Stack Engineering Intern",
        "domain": "Full Stack Web Development",
        "employment_type": "Internship",
        "work_arrangement": "Hybrid",
        "location": "Mumbai, India",
        "education_requirement": "Pre-final / final year engineering student",
        "experience_requirement": "Fresher",
        "openings": 6,
        "description": "Join our fast-paced commerce team building storefront components, shopping carts, and order fulfillment views.",
        "responsibilities": "Build accessible UI components, integrate REST endpoints, test cross-browser responsiveness, and optimize web vitals.",
        "mandatory_skills": ["JavaScript", "HTML/CSS", "React"],
        "optional_skills": ["Node.js", "Git", "Redux"]
    },
    {
        "company_name": "Veloce Commerce",
        "title": "MERN Stack Developer",
        "domain": "Full Stack Web Development",
        "employment_type": "Full-Time",
        "work_arrangement": "On-Site",
        "location": "Mumbai, India",
        "education_requirement": "B.Tech in Computer Science / Information Technology",
        "experience_requirement": "1-2 years",
        "openings": 2,
        "description": "Scale real-time logistics mapping tools and customer support chat modules using MongoDB, Express, React, and Node.",
        "responsibilities": "Implement WebSocket listeners, build schema migrations, optimize aggregate queries, and maintain unit test suites.",
        "mandatory_skills": ["Node.js", "React", "MongoDB", "Express"],
        "optional_skills": ["WebSockets", "Redis", "TypeScript"]
    },

    # 4. Backend Engineering
    {
        "company_name": "Apex Fintech Solutions",
        "title": "Backend Systems Engineer",
        "domain": "Backend Engineering",
        "employment_type": "Full-Time",
        "work_arrangement": "Hybrid",
        "location": "Mumbai, India",
        "education_requirement": "B.Tech / B.E. in Computer Science",
        "experience_requirement": "1-3 years",
        "openings": 3,
        "description": "Build fault-tolerant transaction settlement engines and microservices handling millions of daily banking events.",
        "responsibilities": "Design ACID-compliant database schemas, implement idempotent REST/gRPC endpoints, and optimize query latency.",
        "mandatory_skills": ["Python", "SQL", "FastAPI"],
        "optional_skills": ["PostgreSQL", "Redis", "Kafka", "Docker"]
    },
    {
        "company_name": "Apex Fintech Solutions",
        "title": "Backend Developer Intern",
        "domain": "Backend Engineering",
        "employment_type": "Internship",
        "work_arrangement": "Remote",
        "location": "Remote",
        "education_requirement": "Pursuing B.Tech/MCA in Computer Science",
        "experience_requirement": "Fresher",
        "openings": 4,
        "description": "Assist in building API microservices, documentation with OpenAPI/Swagger, and integration test coverage.",
        "responsibilities": "Write unit and integration tests, implement validation models, and profile slow database queries.",
        "mandatory_skills": ["Python", "SQL"],
        "optional_skills": ["Django", "FastAPI", "Git"]
    },
    {
        "company_name": "CloudScale Systems",
        "title": "Golang Backend Developer",
        "domain": "Backend Engineering",
        "employment_type": "Full-Time",
        "work_arrangement": "Hybrid",
        "location": "Hyderabad, India",
        "education_requirement": "B.Tech / B.E. in CS or equivalent",
        "experience_requirement": "1-3 years",
        "openings": 2,
        "description": "Design high-concurrency microservices, network proxies, and control-plane managers in Go.",
        "responsibilities": "Write goroutine-safe distributed queues, implement gRPC interfaces, and monitor runtime memory allocations.",
        "mandatory_skills": ["Go", "Distributed Systems", "SQL"],
        "optional_skills": ["Docker", "Kubernetes", "gRPC"]
    },
    {
        "company_name": "StackNova Labs",
        "title": "Java Spring Boot Developer",
        "domain": "Backend Engineering",
        "employment_type": "Full-Time",
        "work_arrangement": "On-Site",
        "location": "Bengaluru, India",
        "education_requirement": "B.Tech/B.E. in Computer Science",
        "experience_requirement": "0-2 years",
        "openings": 3,
        "description": "Develop enterprise REST APIs using Spring Boot, Hibernate ORM, and relational databases.",
        "responsibilities": "Implement Spring Security JWT authentication, write repository queries, and manage Maven dependencies.",
        "mandatory_skills": ["Java", "Spring Boot", "SQL"],
        "optional_skills": ["Hibernate", "PostgreSQL", "JUnit"]
    },

    # 5. Frontend Engineering
    {
        "company_name": "FrontendForge Studio",
        "title": "React Frontend Developer",
        "domain": "Frontend Engineering",
        "employment_type": "Full-Time",
        "work_arrangement": "Hybrid",
        "location": "Noida, India",
        "education_requirement": "B.Tech / BCA / MCA in CS / Design",
        "experience_requirement": "1-3 years",
        "openings": 3,
        "description": "Craft high-performance, pixel-perfect user interfaces with smooth 60fps animations and resilient state management.",
        "responsibilities": "Build accessible UI components, manage global state, implement client-side caching, and optimize core web vitals.",
        "mandatory_skills": ["JavaScript", "React", "CSS", "HTML"],
        "optional_skills": ["TypeScript", "Next.js", "Tailwind CSS", "Framer Motion"]
    },
    {
        "company_name": "FrontendForge Studio",
        "title": "Frontend Engineering Intern",
        "domain": "Frontend Engineering",
        "employment_type": "Internship",
        "work_arrangement": "Remote",
        "location": "Remote",
        "education_requirement": "Enrolled in B.Tech / BCA",
        "experience_requirement": "Fresher",
        "openings": 5,
        "description": "Learn and build interactive dashboard widgets, form validations, and dark/light theme systems.",
        "responsibilities": "Convert Figma designs to clean React components, write component unit tests with Vitest/Jest, and resolve UI glitches.",
        "mandatory_skills": ["HTML", "CSS", "JavaScript"],
        "optional_skills": ["React", "Git", "Figma"]
    },
    {
        "company_name": "PixelCraft Interactive",
        "title": "Vue / Nuxt Frontend Engineer",
        "domain": "Frontend Engineering",
        "employment_type": "Full-Time",
        "work_arrangement": "Hybrid",
        "location": "Pune, India",
        "education_requirement": "B.Tech or equivalent in IT/CS",
        "experience_requirement": "0-2 years",
        "openings": 2,
        "description": "Develop server-rendered web applications with Nuxt.js, Pinia state stores, and Tailwind CSS.",
        "responsibilities": "Build reusable component libraries, integrate REST endpoints, and implement dynamic routing with route guards.",
        "mandatory_skills": ["JavaScript", "Vue.js", "HTML/CSS"],
        "optional_skills": ["TypeScript", "Nuxt.js", "Tailwind CSS"]
    },
    {
        "company_name": "PixelCraft Interactive",
        "title": "Web UI Developer (Junior)",
        "domain": "Frontend Engineering",
        "employment_type": "Full-Time",
        "work_arrangement": "On-Site",
        "location": "Pune, India",
        "education_requirement": "Degree in Computer Science, Graphic Design, or Web Technologies",
        "experience_requirement": "0-1 years",
        "openings": 2,
        "description": "Focus on responsive layouts, typography, micro-interactions, and cross-device compatibility.",
        "responsibilities": "Maintain CSS utility classes, implement accessible ARIA attributes, and optimize asset loading times.",
        "mandatory_skills": ["HTML", "CSS", "JavaScript"],
        "optional_skills": ["React", "Sass", "Responsive Design"]
    },

    # 6. Mobile App Development
    {
        "company_name": "SwiftWave Mobility",
        "title": "Flutter Mobile Developer",
        "domain": "Mobile App Development",
        "employment_type": "Full-Time",
        "work_arrangement": "Hybrid",
        "location": "Chennai, India",
        "education_requirement": "B.Tech/B.E. in CS/IT",
        "experience_requirement": "1-3 years",
        "openings": 3,
        "description": "Develop cross-platform iOS and Android applications using Flutter and Dart with clean BLoC architecture.",
        "responsibilities": "Build custom widget animations, integrate native platform channels, configure push notifications, and release app builds.",
        "mandatory_skills": ["Flutter", "Dart", "Mobile App Development"],
        "optional_skills": ["Firebase", "REST APIs", "Git"]
    },
    {
        "company_name": "SwiftWave Mobility",
        "title": "React Native Intern",
        "domain": "Mobile App Development",
        "employment_type": "Internship",
        "work_arrangement": "Remote",
        "location": "Remote",
        "education_requirement": "Pursuing B.Tech / BCA",
        "experience_requirement": "Fresher",
        "openings": 4,
        "description": "Build mobile user interfaces with React Native, Expo, and standard navigation libraries.",
        "responsibilities": "Implement mobile screens, handle local async storage, connect backend REST APIs, and debug simulator issues.",
        "mandatory_skills": ["JavaScript", "React Native"],
        "optional_skills": ["React", "TypeScript", "Redux"]
    },
    {
        "company_name": "SwiftWave Mobility",
        "title": "Android Developer (Kotlin)",
        "domain": "Mobile App Development",
        "employment_type": "Full-Time",
        "work_arrangement": "On-Site",
        "location": "Chennai, India",
        "education_requirement": "B.Tech in CS/IT",
        "experience_requirement": "0-2 years",
        "openings": 2,
        "description": "Design modern native Android apps following Material Design 3 and Jetpack Compose paradigms.",
        "responsibilities": "Write coroutines for asynchronous tasks, implement Room database caching, and manage Gradle dependencies.",
        "mandatory_skills": ["Kotlin", "Android", "Java"],
        "optional_skills": ["Jetpack Compose", "Coroutines", "SQLite"]
    },
    {
        "company_name": "Veloce Commerce",
        "title": "iOS Developer Trainee",
        "domain": "Mobile App Development",
        "employment_type": "Full-Time",
        "work_arrangement": "Hybrid",
        "location": "Mumbai, India",
        "education_requirement": "B.Tech/B.E. in Computer Science",
        "experience_requirement": "0-1 years",
        "openings": 2,
        "description": "Build fast consumer-facing checkout and order tracking screens using Swift and SwiftUI.",
        "responsibilities": "Implement SwiftUI views, handle location permissions, and write automated UI tests with XCTest.",
        "mandatory_skills": ["Swift", "iOS", "Mobile App Development"],
        "optional_skills": ["SwiftUI", "CocoaPods", "Git"]
    },

    # 7. Cloud & DevOps
    {
        "company_name": "CloudScale Systems",
        "title": "Junior DevOps Engineer",
        "domain": "Cloud & DevOps",
        "employment_type": "Full-Time",
        "work_arrangement": "Hybrid",
        "location": "Hyderabad, India",
        "education_requirement": "B.Tech in Computer Science, IT, or Electronics",
        "experience_requirement": "0-2 years",
        "openings": 3,
        "description": "Automate infrastructure provisioning with Terraform, maintain CI/CD pipelines, and monitor server health.",
        "responsibilities": "Write GitHub Actions workflows, manage Docker container images, configure Prometheus alerts, and troubleshoot Linux environments.",
        "mandatory_skills": ["Linux", "Docker", "CI/CD", "Git"],
        "optional_skills": ["Kubernetes", "AWS", "Terraform", "Python"]
    },
    {
        "company_name": "CloudScale Systems",
        "title": "Cloud Infrastructure Intern",
        "domain": "Cloud & DevOps",
        "employment_type": "Internship",
        "work_arrangement": "Remote",
        "location": "Remote",
        "education_requirement": "Enrolled in B.Tech / BCA",
        "experience_requirement": "Fresher",
        "openings": 3,
        "description": "Learn cloud resource management, automated scripts, and container deployment best practices.",
        "responsibilities": "Write Bash and Python utility scripts, document deployment runs, and assist in cloud cost optimization audits.",
        "mandatory_skills": ["Linux", "Bash", "Git"],
        "optional_skills": ["Docker", "AWS", "Python"]
    },
    {
        "company_name": "Sentinel Cloud Security",
        "title": "Site Reliability Engineer (SRE)",
        "domain": "Cloud & DevOps",
        "employment_type": "Full-Time",
        "work_arrangement": "Hybrid",
        "location": "Hyderabad, India",
        "education_requirement": "B.Tech/B.E. in CS/IT",
        "experience_requirement": "1-3 years",
        "openings": 2,
        "description": "Ensure five-nines service uptime, optimize latency bottlenecks, and lead incident response automation.",
        "responsibilities": "Manage Kubernetes clusters, write Grafana dashboards, implement automated canary deployments, and participate in blameless postmortems.",
        "mandatory_skills": ["Kubernetes", "Docker", "Linux", "Python"],
        "optional_skills": ["Terraform", "Grafana", "Prometheus", "Golang"]
    },
    {
        "company_name": "Sentinel Cloud Security",
        "title": "AWS Cloud Engineer",
        "domain": "Cloud & DevOps",
        "employment_type": "Full-Time",
        "work_arrangement": "On-Site",
        "location": "Hyderabad, India",
        "education_requirement": "B.Tech in CS/IT with AWS certification preferred",
        "experience_requirement": "0-2 years",
        "openings": 2,
        "description": "Architect secure VPC networks, configure IAM role policies, and manage RDS/S3 cloud services.",
        "responsibilities": "Provision AWS CloudFormation/Terraform stacks, configure API Gateways, and audit security compliance logs.",
        "mandatory_skills": ["AWS", "Linux", "Cloud Computing"],
        "optional_skills": ["Terraform", "Python", "Docker"]
    },

    # 8. Cybersecurity
    {
        "company_name": "CyberShield Defense",
        "title": "Junior Cybersecurity Analyst",
        "domain": "Cybersecurity",
        "employment_type": "Full-Time",
        "work_arrangement": "Hybrid",
        "location": "Bengaluru, India",
        "education_requirement": "B.Tech/B.Sc in Cyber Security, CS, or IT",
        "experience_requirement": "0-2 years",
        "openings": 3,
        "description": "Monitor Security Operations Center (SOC) telemetry, investigate alerts, and execute incident containment protocols.",
        "responsibilities": "Analyze firewall and SIEM logs, assist in malware analysis, and generate vulnerability remediation tickets.",
        "mandatory_skills": ["Cybersecurity", "Networking", "Linux"],
        "optional_skills": ["Wireshark", "Python", "SIEM", "Nmap"]
    },
    {
        "company_name": "CyberShield Defense",
        "title": "Security Assessment & Pen Testing Intern",
        "domain": "Cybersecurity",
        "employment_type": "Internship",
        "work_arrangement": "Remote",
        "location": "Remote",
        "education_requirement": "Enrolled in B.Tech in CS/IT with interest in ethical hacking",
        "experience_requirement": "Fresher",
        "openings": 2,
        "description": "Perform web application penetration testing based on the OWASP Top 10 vulnerabilities.",
        "responsibilities": "Audit source code for security flaws, execute Burp Suite scans, and write detailed vulnerability reports.",
        "mandatory_skills": ["Cybersecurity", "Web Security", "OWASP"],
        "optional_skills": ["Burp Suite", "Python", "Linux"]
    },
    {
        "company_name": "Sentinel Cloud Security",
        "title": "Application Security Engineer",
        "domain": "Cybersecurity",
        "employment_type": "Full-Time",
        "work_arrangement": "Hybrid",
        "location": "Hyderabad, India",
        "education_requirement": "B.Tech in Computer Science / Information Security",
        "experience_requirement": "1-3 years",
        "openings": 2,
        "description": "Integrate SAST/DAST tooling into CI/CD pipelines, conduct threat modeling sessions, and review developer PRs.",
        "responsibilities": "Configure vulnerability scanners (SonarQube, Snyk), assist developers in fixing CVEs, and design secure authentication flows.",
        "mandatory_skills": ["Application Security", "Python", "Cryptography"],
        "optional_skills": ["Docker", "OWASP", "CI/CD"]
    },
    {
        "company_name": "CyberShield Defense",
        "title": "Network Security Trainee",
        "domain": "Cybersecurity",
        "employment_type": "Full-Time",
        "work_arrangement": "On-Site",
        "location": "Bengaluru, India",
        "education_requirement": "B.Tech in CS/ECE/IT",
        "experience_requirement": "0-1 years",
        "openings": 2,
        "description": "Manage VPN configurations, intrusion detection systems (IDS), and network traffic segmentation.",
        "responsibilities": "Inspect packet captures with Wireshark, verify firewall ACLs, and maintain secure network topology documentation.",
        "mandatory_skills": ["Networking", "Cybersecurity", "TCP/IP"],
        "optional_skills": ["Linux", "Wireshark", "Cisco"]
    },

    # 9. Embedded Systems & IoT
    {
        "company_name": "SiliconSense IoT",
        "title": "Embedded Software Engineer",
        "domain": "Embedded Systems & IoT",
        "employment_type": "Full-Time",
        "work_arrangement": "On-Site",
        "location": "Hyderabad, India",
        "education_requirement": "B.Tech/B.E. in Electronics & Communication, Electrical, or CS",
        "experience_requirement": "0-2 years",
        "openings": 3,
        "description": "Write firmware for ARM Cortex-M microcontrollers, debug hardware interfaces, and optimize battery lifespan.",
        "responsibilities": "Implement I2C, SPI, and UART device drivers in C/C++, write unit tests with hardware-in-the-loop, and review schematics.",
        "mandatory_skills": ["C", "C++", "Embedded Systems"],
        "optional_skills": ["ARM", "RTOS", "Microcontrollers", "I2C/SPI"]
    },
    {
        "company_name": "SiliconSense IoT",
        "title": "IoT Systems Intern",
        "domain": "Embedded Systems & IoT",
        "employment_type": "Internship",
        "work_arrangement": "Hybrid",
        "location": "Hyderabad, India",
        "education_requirement": "Pre-final / final year in ECE, EEE, or CS",
        "experience_requirement": "Fresher",
        "openings": 4,
        "description": "Connect edge sensor nodes to MQTT brokers and cloud gateways with ESP32 and Raspberry Pi platforms.",
        "responsibilities": "Program ESP32 boards, handle sensor readings, test MQTT payload encoding, and create local telemetry dashboards.",
        "mandatory_skills": ["C", "Embedded Systems", "IoT"],
        "optional_skills": ["Python", "Arduino", "MQTT", "ESP32"]
    },
    {
        "company_name": "AeroDynamics IoT",
        "title": "RTOS Firmware Engineer",
        "domain": "Embedded Systems & IoT",
        "employment_type": "Full-Time",
        "work_arrangement": "On-Site",
        "location": "Bengaluru, India",
        "education_requirement": "B.Tech/M.Tech in ECE / Aerospace / CS",
        "experience_requirement": "1-3 years",
        "openings": 2,
        "description": "Design mission-critical deterministic real-time firmware using FreeRTOS or Zephyr OS.",
        "responsibilities": "Design thread synchronization primitives, manage memory pools, debug timing jitter with logic analyzers, and ensure safety standards.",
        "mandatory_skills": ["C++", "RTOS", "Embedded Systems"],
        "optional_skills": ["FreeRTOS", "Linux", "CAN Bus"]
    },
    {
        "company_name": "AeroDynamics IoT",
        "title": "Hardware & IoT Integration Engineer",
        "domain": "Embedded Systems & IoT",
        "employment_type": "Full-Time",
        "work_arrangement": "On-Site",
        "location": "Bengaluru, India",
        "education_requirement": "B.Tech in ECE / Instrumentation",
        "experience_requirement": "0-2 years",
        "openings": 2,
        "description": "Bridge hardware prototypes with telemetry streaming servers and cloud ingestion pipelines.",
        "responsibilities": "Perform board bring-up, solder test points, write Python test automation scripts, and document PCB revisions.",
        "mandatory_skills": ["C", "IoT", "Microcontrollers"],
        "optional_skills": ["Python", "PCB Design", "Soldering"]
    },

    # 10. UI/UX & Product Design
    {
        "company_name": "PixelCraft Interactive",
        "title": "Junior UI/UX Designer",
        "domain": "UI/UX & Product Design",
        "employment_type": "Full-Time",
        "work_arrangement": "Hybrid",
        "location": "Pune, India",
        "education_requirement": "Degree in Interaction Design, Human-Computer Interaction, CS, or Portfolio equivalent",
        "experience_requirement": "0-2 years",
        "openings": 2,
        "description": "Design intuitive user flows, high-fidelity wireframes, design systems, and interactive prototypes.",
        "responsibilities": "Conduct user research interviews, create Figma component libraries, test usability with target personas, and prepare dev handoffs.",
        "mandatory_skills": ["Figma", "UI/UX Design", "Wireframing"],
        "optional_skills": ["Prototyping", "User Research", "Design Systems", "HTML/CSS"]
    },
    {
        "company_name": "PixelCraft Interactive",
        "title": "Product Design Intern",
        "domain": "UI/UX & Product Design",
        "employment_type": "Internship",
        "work_arrangement": "Remote",
        "location": "Remote",
        "education_requirement": "Enrolled in Design or Engineering degree with strong design portfolio",
        "experience_requirement": "Fresher",
        "openings": 3,
        "description": "Assist our lead product designers with micro-animations, iconography, design system tokens, and usability audits.",
        "responsibilities": "Create variant states for design components, record user testing sessions, and build interactive Figma click-through demos.",
        "mandatory_skills": ["Figma", "UI/UX Design"],
        "optional_skills": ["Adobe XD", "Illustrator", "Prototyping"]
    },
    {
        "company_name": "StackNova Labs",
        "title": "Product UX Researcher",
        "domain": "UI/UX & Product Design",
        "employment_type": "Full-Time",
        "work_arrangement": "Hybrid",
        "location": "Bengaluru, India",
        "education_requirement": "Degree in Psychology, HCI, Design, or related",
        "experience_requirement": "1-3 years",
        "openings": 1,
        "description": "Translate user sentiment and behavior data into core product requirements, journey maps, and feature specs.",
        "responsibilities": "Organize card sorting exercises, analyze funnel drop-off analytics, and deliver research readouts to engineering teams.",
        "mandatory_skills": ["User Research", "UI/UX Design", "Usability Testing"],
        "optional_skills": ["Figma", "Data Analysis", "Journey Mapping"]
    },
    {
        "company_name": "FrontendForge Studio",
        "title": "Design Systems Specialist",
        "domain": "UI/UX & Product Design",
        "employment_type": "Full-Time",
        "work_arrangement": "On-Site",
        "location": "Noida, India",
        "education_requirement": "Degree in Design, CS, or equivalent experience",
        "experience_requirement": "0-2 years",
        "openings": 2,
        "description": "Bridge the gap between design and code by maintaining design tokens, accessibility standards, and Figma libraries.",
        "responsibilities": "Define color palettes and typography scales, ensure WCAG 2.1 AA accessibility, and collaborate with React engineers.",
        "mandatory_skills": ["Figma", "Design Systems", "UI/UX Design"],
        "optional_skills": ["HTML/CSS", "Accessibility", "Tailwind CSS"]
    }
]


def seed_job_portal_data(db: Session):
    """
    Idempotent seeder for sample companies and job listings.
    Ensures all 10 domains have rich illustrative opportunities clearly marked as demo.
    """
    existing_demo_jobs = db.query(JobListing).filter(JobListing.is_demo == True).count()
    if existing_demo_jobs >= len(SAMPLE_JOBS):
        logger.info(f"Job portal demo data already seeded ({existing_demo_jobs} listings). Skipping.")
        return

    logger.info("Seeding job portal demo companies and listings...")

    # 1. Seed or retrieve companies
    company_map = {}
    for c_data in SAMPLE_COMPANIES:
        company = db.query(Company).filter(Company.name == c_data["name"]).first()
        if not company:
            company = Company(
                name=c_data["name"],
                industry=c_data["industry"],
                domain=c_data["domain"],
                description=c_data["description"],
                website=c_data["website"],
                logo_emoji=c_data["logo_emoji"],
                headquarters=c_data["headquarters"],
                is_demo=True
            )
            db.add(company)
            db.flush()
        else:
            # Update missing attributes
            company.domain = c_data["domain"]
            company.description = c_data["description"]
            company.website = c_data["website"]
            company.logo_emoji = c_data["logo_emoji"]
            company.headquarters = c_data["headquarters"]
            company.is_demo = True
            db.flush()
        
        company_map[company.name] = company

    # 2. Seed Job Listings
    now = datetime.now(timezone.utc)
    seeded_count = 0

    for j_data in SAMPLE_JOBS:
        company = company_map.get(j_data["company_name"])
        if not company:
            continue

        # Check if job already exists
        existing_job = db.query(JobListing).filter(
            JobListing.company_id == company.id,
            JobListing.title == j_data["title"]
        ).first()

        if existing_job:
            continue

        deadline = now + timedelta(days=45)
        job = JobListing(
            company_id=company.id,
            title=j_data["title"],
            domain=j_data["domain"],
            employment_type=j_data["employment_type"],
            work_arrangement=j_data["work_arrangement"],
            location=j_data["location"],
            education_requirement=j_data["education_requirement"],
            experience_requirement=j_data["experience_requirement"],
            openings=j_data["openings"],
            description=j_data["description"],
            responsibilities=j_data["responsibilities"],
            deadline=deadline,
            is_published=True,
            is_closed=False,
            is_demo=True
        )
        db.add(job)
        db.flush()

        # Add mandatory skills
        for skill_name in j_data.get("mandatory_skills", []):
            req = JobSkillRequirement(
                job_listing_id=job.id,
                skill_name=skill_name,
                is_mandatory=True
            )
            db.add(req)

        # Add optional skills
        for skill_name in j_data.get("optional_skills", []):
            req = JobSkillRequirement(
                job_listing_id=job.id,
                skill_name=skill_name,
                is_mandatory=False
            )
            db.add(req)

        seeded_count += 1

    db.commit()
    logger.info(f"Successfully seeded {seeded_count} demo job listings across {len(company_map)} companies.")


def seed_complete_demo_platform(db: Session):
    """
    Seeds comprehensive, realistic, and fully-interactive demo data
    for Student, Faculty, Admin, and Company Recruiter workspaces.
    """
    logger.info("Initializing comprehensive demo dataset for CareerOS platform...")
    now = datetime.now(timezone.utc)

    # 1. Primary Demo Student: Alex Chen (student@careeros.edu)
    student = db.query(User).filter(User.email == "student@careeros.edu").first()
    if not student:
        student = User(
            name="Alex Chen",
            email="student@careeros.edu",
            password_hash=get_password_hash("password123"),
            role=Role.STUDENT.value,
            learning_xp=2850,
            streak_days=14,
            is_active=True
        )
        db.add(student)
        db.commit()
        db.refresh(student)
    else:
        student.name = "Alex Chen"
        student.learning_xp = max(student.learning_xp or 0, 2850)
        student.streak_days = max(student.streak_days or 0, 14)
        student.role = Role.STUDENT.value
        db.commit()

    # Student Profile
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == student.id).first()
    if not profile:
        profile = StudentProfile(user_id=student.id)
        db.add(profile)
    
    profile.university = "Indian Institute of Information Technology"
    profile.degree = "B.Tech Computer Science & Engineering"
    profile.semester = "Semester 6"
    profile.department = "Computer Science & Engineering"
    profile.career_goal = "Full-Stack AI Engineer"
    profile.bio = "Passionate 3rd-year CS student focusing on full-stack web architectures, distributed systems, and generative AI integrations. Solved 120+ algorithmic challenges."
    profile.github_username = "alexchen-dev"
    profile.linkedin_url = "https://linkedin.com/in/alexchen-dev"
    profile.interests = "Distributed Systems, LLM Agents, Next.js, Cloud Architecture"
    db.commit()
    db.refresh(profile)

    # 2. Seed Rich Verified & Developing Skills
    demo_skills = [
        {"name": "Python", "category": "Programming Languages", "pct": 92, "ev": "Coding Arena • 4 Projects • GitHub", "st": "Verified"},
        {"name": "Data Structures & Algorithms", "category": "CS Core", "pct": 88, "ev": "45 Solved Problems • Top 5% Rank", "st": "Verified"},
        {"name": "React & Vite", "category": "Frontend Engineering", "pct": 85, "ev": "3 Deployed Applications • Tailwind", "st": "Verified"},
        {"name": "FastAPI & REST APIs", "category": "Backend Engineering", "pct": 84, "ev": "High-throughput Microservices", "st": "Verified"},
        {"name": "SQL & Database Architecture", "category": "Databases", "pct": 78, "ev": "Schema Normalization & Indexing", "st": "Developing"},
        {"name": "Machine Learning & PyTorch", "category": "AI / ML", "pct": 74, "ev": "NeuralVision Computer Vision Model", "st": "Developing"},
        {"name": "Docker & Containerization", "category": "Cloud & DevOps", "pct": 70, "ev": "Automated Multi-Stage CI/CD", "st": "Developing"},
        {"name": "Git & Open Source", "category": "Dev Tools", "pct": 90, "ev": "180+ Commits • 18 Repositories", "st": "Verified"}
    ]

    for s_item in demo_skills:
        skill = db.query(Skill).filter(Skill.name == s_item["name"]).first()
        if not skill:
            skill = Skill(
                user_id=student.id,
                name=s_item["name"],
                category=s_item["category"],
                percentage=s_item["pct"],
                status=s_item["st"],
                evidence=s_item["ev"]
            )
            db.add(skill)
            db.flush()
        else:
            skill.user_id = student.id
            skill.percentage = s_item["pct"]
            skill.status = s_item["st"]
            skill.evidence = s_item["ev"]
            db.flush()

        # Link to StudentSkill
        st_skill = db.query(StudentSkill).filter(StudentSkill.student_id == profile.id, StudentSkill.skill_id == skill.id).first()
        if not st_skill:
            st_skill = StudentSkill(student_id=profile.id, skill_id=skill.id, proficiency=s_item["pct"])
            db.add(st_skill)
        else:
            st_skill.proficiency = s_item["pct"]

    db.commit()

    # 3. Seed Realistic Projects
    demo_projects = [
        {
            "title": "CareerOS AI Platform",
            "category": "Full-Stack Dev",
            "description": "Comprehensive AI career operating system bridging curriculum learning with industry hiring through verifiable evidence and deterministic skill scoring.",
            "tech_stack": ["React", "FastAPI", "SQLite", "Tailwind CSS", "Gemini 2.5 Flash"],
            "github_url": "https://github.com/alexchen-dev/careeros",
            "demo_url": "http://127.0.0.1:5173",
            "verified_status": "Verified by Faculty",
            "verified_by": "Prof. Sarah Jenkins",
            "evidence_score": "96/100",
            "metrics": "Sub-50ms API response latency, 100% test pass rate"
        },
        {
            "title": "NeuralVision Object Classifier",
            "category": "AI / ML",
            "description": "Real-time multi-class object detection and classification pipeline with PyTorch, OpenCV, and WebSockets live streaming.",
            "tech_stack": ["PyTorch", "Python", "OpenCV", "FastAPI", "WebSockets"],
            "github_url": "https://github.com/alexchen-dev/neuralvision",
            "demo_url": "https://neuralvision.example.com",
            "verified_status": "Verified by Faculty",
            "verified_by": "Dr. Arvind Rao",
            "evidence_score": "92/100",
            "metrics": "94.2% top-1 accuracy on custom evaluation benchmarks"
        },
        {
            "title": "Distributed In-Memory Cache",
            "category": "Systems & Cloud",
            "description": "Distributed thread-safe in-memory cache with consistent hashing ring, LRU eviction policy, and asynchronous write-through persistence.",
            "tech_stack": ["Python", "Redis", "Docker", "AsyncIO"],
            "github_url": "https://github.com/alexchen-dev/dist-cache",
            "demo_url": "https://cache.example.com",
            "verified_status": "Verified by Faculty",
            "verified_by": "Prof. Sarah Jenkins",
            "evidence_score": "88/100",
            "metrics": "Handles 15,000 req/sec with sub-millisecond p99 latency"
        },
        {
            "title": "FinEdge Microservices Engine",
            "category": "Backend Engineering",
            "description": "Fault-tolerant transaction ledger processing engine with double-entry bookkeeping, idempotency keys, and tamper-evident audit logs.",
            "tech_stack": ["FastAPI", "PostgreSQL", "Docker", "Kafka"],
            "github_url": "https://github.com/alexchen-dev/finedge-engine",
            "demo_url": "",
            "verified_status": "Pending Review",
            "verified_by": "Submitted for Faculty Review",
            "evidence_score": "82/100",
            "metrics": "Zero lost transactions across 50,000 simulated stress tests"
        }
    ]

    for p_data in demo_projects:
        existing_proj = db.query(Project).filter(
            Project.user_id == student.id,
            Project.title == p_data["title"]
        ).first()
        if not existing_proj:
            proj = Project(
                user_id=student.id,
                student_id=profile.id,
                title=p_data["title"],
                category=p_data["category"],
                description=p_data["description"],
                tech_stack=p_data["tech_stack"],
                github_url=p_data["github_url"],
                demo_url=p_data["demo_url"],
                verified_status=p_data["verified_status"],
                verified_by=p_data["verified_by"],
                evidence_score=p_data["evidence_score"],
                metrics=p_data["metrics"]
            )
            db.add(proj)
    db.commit()

    # 4. Seed Coding Submissions
    submissions_data = [
        {"ch_id": "two-sum", "title": "Two Sum", "runtime": "42 ms", "mem": "16.4 MB"},
        {"ch_id": "valid-anagram", "title": "Valid Anagram", "runtime": "36 ms", "mem": "16.1 MB"},
        {"ch_id": "binary-search", "title": "Binary Search", "runtime": "28 ms", "mem": "15.9 MB"},
        {"ch_id": "longest-substring", "title": "Longest Substring Without Repeating Characters", "runtime": "58 ms", "mem": "17.0 MB"}
    ]
    for sub in submissions_data:
        existing_sub = db.query(CodingSubmission).filter(
            CodingSubmission.user_id == student.id,
            CodingSubmission.challenge_id == sub["ch_id"]
        ).first()
        if not existing_sub:
            s_obj = CodingSubmission(
                user_id=student.id,
                student_id=profile.id,
                challenge_id=sub["ch_id"],
                challenge_title=sub["title"],
                language="python",
                code="# Verified optimal submission\nclass Solution:\n    pass",
                status="Accepted",
                passed=True,
                runtime=sub["runtime"],
                memory=sub["mem"]
            )
            db.add(s_obj)
    db.commit()

    # 5. Seed Resume Analysis
    resume = db.query(Resume).filter(Resume.user_id == student.id).first()
    if not resume:
        resume = Resume(
            user_id=student.id,
            student_id=profile.id,
            file_name="Alex_Chen_SWE_Resume.pdf",
            file_path="Alex_Chen_SWE_Resume.pdf",
            ats_score=88,
            match_rating="High Match",
            detected_skills=["Python", "FastAPI", "React", "Data Structures", "SQL", "Docker", "Git", "PyTorch", "System Design", "REST APIs"],
            strengths=[
                "Strong technical evidence: 4 verified production projects with live demos and repository links.",
                "High competitive coding performance (Top 5% batch percentile, 120+ solved problems).",
                "Demonstrated end-to-end full stack proficiency across Python backend and modern React UI."
            ],
            weaknesses=[
                "Could include formal cloud certification (AWS Certified Solutions Architect or GCP Associate Cloud Engineer).",
                "More explicit performance metrics on database indexing query reduction in project descriptions."
            ],
            suggestions=[
                "Quantify throughput and latency benchmarks for the FinEdge microservices project.",
                "Add section highlighting institutional faculty verification and Skill Passport URL."
            ],
            raw_text="Alex Chen - Full Stack AI Engineer. Proficient in Python, React, FastAPI, SQL, Docker."
        )
        db.add(resume)
        db.flush()

        res_analysis = ResumeAnalysis(
            resume_id=resume.id,
            score=88,
            feedback="Well-structured technical resume with strong verified project evidence and high keyword match."
        )
        db.add(res_analysis)
        db.commit()

    # 6. Seed GitHub Profile
    gh = db.query(GithubProfile).filter(GithubProfile.user_id == student.id).first()
    if not gh:
        gh = GithubProfile(
            user_id=student.id,
            student_id=profile.id,
            username="alexchen-dev",
            avatar_url="https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150&auto=format&fit=crop&q=80",
            bio="Building full-stack AI and distributed systems. 3rd-year CS student.",
            public_repos=18,
            total_stars=48,
            total_commits=342,
            github_score=88,
            evidence_strength="High",
            languages=[
                {"name": "Python", "percentage": 48, "color": "#3572A5"},
                {"name": "JavaScript / React", "percentage": 32, "color": "#F7DF1E"},
                {"name": "SQL", "percentage": 12, "color": "#4f78ff"},
                {"name": "C++", "percentage": 8, "color": "#F34B7D"}
            ],
            top_repositories=[
                {"name": "careeros-core", "desc": "AI career operating system for university students", "stars": 24, "forks": 7, "language": "Python / React", "url": "https://github.com/alexchen-dev/careeros"},
                {"name": "neuralvision-py", "desc": "Real-time PyTorch computer vision inference engine", "stars": 16, "forks": 4, "language": "Python", "url": "https://github.com/alexchen-dev/neuralvision"},
                {"name": "distributed-cache", "desc": "High-concurrency LRU cache with consistent hashing", "stars": 8, "forks": 2, "language": "Python", "url": "https://github.com/alexchen-dev/dist-cache"}
            ]
        )
        db.add(gh)
        db.commit()

    # 7. Seed Roadmap Tasks
    existing_tasks = db.query(RoadmapTask).filter(RoadmapTask.user_id == student.id).count()
    if existing_tasks == 0:
        tasks_data = [
            (1, "Master Core Programming Language Concepts & OOP", True),
            (1, "Solve 50 Easy & Medium Algorithmic Challenges", True),
            (1, "Understand Asymptotic Analysis & Memory Management", True),
            (2, "Build full-featured application for Full-Stack AI Engineer", True),
            (2, "Implement automated unit testing & CI/CD workflow", True),
            (2, "Connect relational / NoSQL database with migrations", False),
            (3, "Containerize project with Dockerfile and compose", False),
            (4, "Complete 5 Mock Technical Coding Interviews", False),
        ]
        for p_num, t_title, is_done in tasks_data:
            t = RoadmapTask(
                user_id=student.id,
                phase_number=p_num,

                task_title=t_title,
                is_completed=is_done
            )
            db.add(t)
        db.commit()

    # 8. Seed AI Mentor Conversation
    existing_chat = db.query(ChatSession).filter(ChatSession.user_id == student.id).first()
    if not existing_chat:
        chat_sess = ChatSession(
            user_id=student.id,
            title="Real-Time System Design Architecture"
        )
        db.add(chat_sess)
        db.commit()
        db.refresh(chat_sess)

        m1 = ChatMessage(
            session_id=chat_sess.id,
            role="user",
            content="How should I structure the architecture for a real-time notification engine with WebSockets and Redis Pub/Sub?"
        )
        m2 = ChatMessage(
            session_id=chat_sess.id,
            role="assistant",
            content="""Here is a robust, production-grade architecture pattern for real-time notification engines:

### 1. High-Level Component Topology
- **Client Connection Gateway**: WebSockets managed by FastAPI or Node.js gateway nodes with JWT authentication on handshake.
- **Message Broker Layer**: Redis Pub/Sub channels (or Redis Streams for guaranteed at-least-once delivery).
- **Worker / Business Logic**: Background task queues that push targeted event payloads.

### 2. Scalability Best Practices
- **Decoupled Gateway**: Keep WebSocket servers stateless by utilizing Redis pub/sub to broadcast messages across cluster nodes.
- **Heartbeat & Reconnection**: Implement exponential backoff on client disconnections with jitter to prevent reconnect stampedes.
- **Message Persistence**: For critical notifications (e.g., job application status updates), persist event state in SQLite/PostgreSQL before broadcasting."""
        )
        db.add(m1)
        db.add(m2)
        db.commit()

    # 9. Seed Job Applications for Alex Chen
    cloud_job = db.query(JobListing).filter(JobListing.title.like("%Full Stack%")).first()
    ai_job = db.query(JobListing).filter(JobListing.title.like("%AI%")).first()

    if cloud_job:
        existing_app1 = db.query(JobApplication).filter(
            JobApplication.job_listing_id == cloud_job.id,
            JobApplication.student_user_id == student.id
        ).first()
        if not existing_app1:
            app1 = JobApplication(
                job_listing_id=cloud_job.id,
                student_user_id=student.id,
                status="SHORTLISTED",
                eligibility_status="ELIGIBLE",
                mandatory_matched=2,
                mandatory_total=2,
                skill_coverage_pct=95,
                applied_at=now - timedelta(days=4)
            )
            db.add(app1)

    if ai_job:
        existing_app2 = db.query(JobApplication).filter(
            JobApplication.job_listing_id == ai_job.id,
            JobApplication.student_user_id == student.id
        ).first()
        if not existing_app2:
            app2 = JobApplication(
                job_listing_id=ai_job.id,
                student_user_id=student.id,
                status="UNDER_REVIEW",
                eligibility_status="ELIGIBLE",
                mandatory_matched=2,
                mandatory_total=2,
                skill_coverage_pct=90,
                applied_at=now - timedelta(days=7)
            )
            db.add(app2)

    db.commit()

    # 10. Seed Additional Student Candidates for Recruiter Search
    candidates_meta = [
        {
            "name": "Maya Sharma",
            "email": "maya.sharma@careeros.edu",
            "degree": "B.Tech AI & Data Science",
            "semester": "Semester 6",
            "goal": "AI / Data Science Specialist",
            "bio": "Deep learning researcher and predictive modeler. Specialized in Transformers, PyTorch, and Big Data feature engineering.",
            "xp": 3100,
            "skills": [
                ("Python", "Programming Languages", 95, "Verified"),
                ("Machine Learning", "AI / ML", 92, "Verified"),
                ("Deep Learning & PyTorch", "AI / ML", 88, "Verified"),
                ("SQL & Data Pipelines", "Databases", 85, "Verified"),
                ("Data Visualization", "Data Science", 88, "Verified")
            ]
        },
        {
            "name": "Rohan Patel",
            "email": "rohan.patel@careeros.edu",
            "degree": "B.Tech Computer Science",
            "semester": "Semester 6",
            "goal": "Cloud Infrastructure & DevOps Engineer",
            "bio": "DevOps practitioner passionate about Kubernetes, Terraform, Prometheus observability, and resilient multi-cloud architecture.",
            "xp": 2700,
            "skills": [
                ("Docker & Kubernetes", "Cloud & DevOps", 90, "Verified"),
                ("Linux & Shell Scripting", "Systems", 92, "Verified"),
                ("CI/CD Automation", "Cloud & DevOps", 86, "Verified"),
                ("Python", "Programming Languages", 82, "Verified"),
                ("AWS / Cloud Architecture", "Cloud & DevOps", 84, "Verified")
            ]
        }
    ]

    for cand in candidates_meta:
        cand_user = db.query(User).filter(User.email == cand["email"]).first()
        if not cand_user:
            cand_user = User(
                name=cand["name"],
                email=cand["email"],
                password_hash=get_password_hash("password123"),
                role=Role.STUDENT.value,
                learning_xp=cand["xp"],
                streak_days=18,
                is_active=True
            )
            db.add(cand_user)
            db.commit()
            db.refresh(cand_user)

            cand_prof = StudentProfile(
                user_id=cand_user.id,
                university="Indian Institute of Information Technology",
                degree=cand["degree"],
                semester=cand["semester"],
                department="Computer Science & Engineering",
                career_goal=cand["goal"],
                bio=cand["bio"]
            )
            db.add(cand_prof)
            db.commit()

            for s_name, s_cat, s_pct, s_st in cand["skills"]:
                s_rec = db.query(Skill).filter(Skill.name == s_name).first()
                if not s_rec:
                    s_rec = Skill(
                        name=s_name,
                        category=s_cat,
                        percentage=s_pct,
                        status=s_st,
                        evidence="Coursework & Verified Projects"
                    )
                    db.add(s_rec)
                    db.flush()

                st_cand_skill = db.query(StudentSkill).filter(
                    StudentSkill.student_id == cand_prof.id,
                    StudentSkill.skill_id == s_rec.id
                ).first()
                if not st_cand_skill:
                    st_cand_skill = StudentSkill(
                        student_id=cand_prof.id,
                        skill_id=s_rec.id,
                        proficiency=s_pct
                    )
                    db.add(st_cand_skill)
            db.commit()

    logger.info("Successfully seeded comprehensive platform demo records!")

