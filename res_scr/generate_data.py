"""Generate sample training datasets for CareerCast."""

import csv
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_DIR.mkdir(exist_ok=True)

RESUMES = [
    ("Experienced Data Scientist with 5 years in machine learning and statistical modeling. Proficient in Python, TensorFlow, PyTorch, SQL, and Data Visualization. Built predictive models for customer churn and recommendation systems. M.S. in Data Science from Stanford University.", "Data Scientist"),
    ("Data Scientist specializing in NLP and deep learning. Skills: Python, Natural Language Processing, Machine Learning, Pandas, Scikit-learn, SQL. Published research on sentiment analysis. B.S. Computer Science, Master of Science in Data Science.", "Data Scientist"),
    ("Senior Data Scientist with expertise in A/B Testing, Statistics, and Machine Learning. Python, R, SQL, Spark, Hadoop. Led team of 4 data scientists. Ph.D. in Statistics.", "Data Scientist"),
    ("Data Scientist Intern at tech startup. Python, Machine Learning, Data Visualization, Matplotlib, Seaborn. Built dashboard for KPI tracking. B.S. Computer Science from University of California, Berkeley.", "Data Scientist"),
    ("Lead Data Scientist driving AI strategy. Deep Learning, Computer Vision, TensorFlow, PyTorch, AWS. 8 years experience. M.S. Computer Science.", "Data Scientist"),
    ("Data Scientist focused on time series forecasting and anomaly detection. Python, SQL, Statistics, Pandas, Scikit-learn. MBA with analytics focus.", "Data Scientist"),
    ("Applied Data Scientist building ML pipelines. Python, Spark, SQL, Machine Learning, ETL. Experience with production ML systems. B.Tech Information Technology.", "Data Scientist"),
    ("Data Scientist with healthcare analytics background. Python, R, Statistics, SQL, Data Mining. HIPAA-compliant data processing. M.S. in Data Science.", "Data Scientist"),
    ("Research Data Scientist in NLP. Python, Natural Language Processing, Deep Learning, PyTorch, Transformers. Published 10+ papers. Ph.D. Computer Science.", "Data Scientist"),
    ("Data Scientist at e-commerce company. Python, Machine Learning, SQL, A/B Testing, Tableau. Customer segmentation and LTV modeling. B.S. Computer Science.", "Data Scientist"),
    ("Junior Data Scientist. Python, Pandas, NumPy, Scikit-learn, SQL, Data Visualization. Kaggle competitions. B.S. Computer Science.", "Data Scientist"),
    ("Data Scientist specializing in fraud detection. Python, Machine Learning, SQL, Spark, Statistics. Real-time scoring systems. M.S. Data Science.", "Data Scientist"),
    ("Data Scientist with finance background. Python, R, SQL, Statistics, Machine Learning. Risk modeling and portfolio optimization. MBA.", "Data Scientist"),
    ("Data Scientist building recommendation engines. Python, Machine Learning, Spark, SQL, TensorFlow. Collaborative filtering expertise. M.S. Computer Science.", "Data Scientist"),
    ("Data Scientist in autonomous vehicles. Python, Computer Vision, Deep Learning, PyTorch, C++. Sensor fusion and object detection. Ph.D.", "Data Scientist"),
    ("Software Engineer with 6 years building scalable web applications. JavaScript, TypeScript, React, Node.js, Python, AWS, Docker. Microservices architecture. B.S. Computer Science.", "Software Engineer"),
    ("Full Stack Developer proficient in React, Angular, Node.js, Python, Django, PostgreSQL. Built SaaS platform serving 100K users. B.S. Computer Science.", "Software Engineer"),
    ("Senior Software Engineer specializing in backend systems. Java, Spring Boot, Python, SQL, Redis, Kubernetes, CI/CD. 10 years experience.", "Software Engineer"),
    ("Software Engineer Intern developing mobile apps. JavaScript, React, Node.js, Git, Agile. Computer Science student at Georgia Tech.", "Software Engineer"),
    ("Backend Developer building REST APIs and GraphQL services. Python, FastAPI, PostgreSQL, Docker, AWS. High-throughput systems. B.Tech.", "Software Engineer"),
    ("Frontend Developer expert in React, TypeScript, Vue.js, CSS. Performance optimization and accessibility. 4 years experience. B.S. Computer Science.", "Software Engineer"),
    ("Software Engineer at fintech startup. Java, Python, SQL, Microservices, AWS, Docker. Payment processing systems. M.S. Computer Science.", "Software Engineer"),
    ("Full Stack Software Engineer. React, Node.js, Python, MongoDB, GraphQL, Docker. E-commerce platform development. B.S. Computer Science.", "Software Engineer"),
    ("Software Engineer building developer tools. Go, Python, TypeScript, Kubernetes, CI/CD. Open source contributor. B.S. Computer Science.", "Software Engineer"),
    ("Technical Lead and Software Engineer. Java, Python, React, AWS, Microservices, Agile, Scrum. Led team of 8 engineers. M.S. Computer Science.", "Software Engineer"),
    ("Software Engineer specializing in distributed systems. Java, Go, Python, Kafka, Redis, Kubernetes. Event-driven architecture. B.S. Computer Science.", "Software Engineer"),
    ("Software Engineer with mobile focus. Swift, Kotlin, React Native, JavaScript, Firebase. iOS and Android apps. B.S. Computer Science.", "Software Engineer"),
    ("Junior Software Engineer. Python, JavaScript, React, SQL, Git, Linux. Recent graduate eager to learn. B.S. Computer Science.", "Software Engineer"),
    ("Software Engineer building real-time systems. C++, Python, Redis, WebSocket, Docker. Low-latency trading platform. M.S. Computer Science.", "Software Engineer"),
    ("Software Engineer at cloud company. Python, Go, AWS, Terraform, Kubernetes, CI/CD. Infrastructure as code. B.S. Computer Science.", "Software Engineer"),
    ("Business Analyst with 4 years bridging business and technology. Excel, SQL, Power BI, Tableau, Agile, JIRA. Requirements gathering and process improvement. MBA.", "Business Analyst"),
    ("Senior Business Analyst in financial services. SQL, Excel, Power BI, Statistics, Project Management. Regulatory compliance reporting. B.A. Economics, MBA.", "Business Analyst"),
    ("Business Analyst specializing in digital transformation. Agile, Scrum, JIRA, SQL, Tableau, Communication. Stakeholder management. B.S. Business Administration.", "Business Analyst"),
    ("Business Analyst with healthcare domain expertise. SQL, Excel, Power BI, Statistics, Project Management. EHR system analysis. M.S. Health Informatics.", "Business Analyst"),
    ("Junior Business Analyst. Excel, SQL, Power BI, Communication, Problem Solving. Data-driven decision support. B.A. Business.", "Business Analyst"),
    ("Business Analyst in e-commerce. SQL, Tableau, A/B Testing, Excel, Agile. Conversion optimization and funnel analysis. B.S. Marketing.", "Business Analyst"),
    ("Lead Business Analyst managing cross-functional teams. SQL, Power BI, Agile, Scrum, JIRA, Project Management. 8 years experience. MBA.", "Business Analyst"),
    ("Business Analyst with supply chain focus. Excel, SQL, SAP, Statistics, Power BI. Inventory optimization. B.S. Supply Chain Management.", "Business Analyst"),
    ("Business Analyst in insurance. SQL, Excel, Power BI, Statistics, Communication. Underwriting process improvement. B.A. Finance.", "Business Analyst"),
    ("Business Analyst supporting product teams. SQL, Tableau, Agile, JIRA, A/B Testing. User story creation and acceptance criteria. B.S. Information Systems.", "Business Analyst"),
    ("Business Analyst with CRM expertise. Salesforce, SQL, Excel, Power BI, Communication. Customer journey mapping. B.A. Business.", "Business Analyst"),
    ("Business Analyst in banking. SQL, Excel, SAS, Power BI, Statistics. Credit risk analysis and reporting. MBA Finance.", "Business Analyst"),
    ("Data Analyst with 3 years experience in business intelligence. SQL, Python, Tableau, Power BI, Excel, Statistics. Dashboard development and reporting. B.S. Statistics.", "Data Analyst"),
    ("Senior Data Analyst building analytics pipelines. SQL, Python, Pandas, Tableau, ETL, Data Warehousing. 6 years experience. M.S. Data Science.", "Data Analyst"),
    ("Data Analyst specializing in marketing analytics. SQL, Python, Google Analytics, Tableau, A/B Testing, Excel. Campaign performance tracking. B.A. Marketing.", "Data Analyst"),
    ("Junior Data Analyst. SQL, Excel, Python, Tableau, Statistics. Creating reports and visualizations. B.S. Computer Science.", "Data Analyst"),
    ("Data Analyst in healthcare. SQL, Python, Power BI, Statistics, Excel. Patient outcome analysis. M.S. Public Health.", "Data Analyst"),
    ("Data Analyst with finance background. SQL, Excel, Python, Power BI, Statistics. Financial modeling and forecasting. B.A. Economics.", "Data Analyst"),
    ("Data Analyst building self-service analytics. SQL, Python, Tableau, Power BI, ETL. Data governance and documentation. B.S. Information Systems.", "Data Analyst"),
    ("Data Analyst in retail. SQL, Python, Excel, Tableau, Statistics. Sales trend analysis and inventory reporting. B.S. Business.", "Data Analyst"),
    ("Data Analyst with SQL expertise. SQL, Python, Pandas, Matplotlib, Excel, Power BI. Ad-hoc analysis and reporting. B.S. Mathematics.", "Data Analyst"),
    ("Data Analyst supporting operations. SQL, Excel, Power BI, Python, Statistics. KPI tracking and process metrics. B.A. Business Administration.", "Data Analyst"),
    ("Data Analyst in sports analytics. Python, SQL, Statistics, Data Visualization, R. Player performance metrics. B.S. Statistics.", "Data Analyst"),
    ("Data Analyst with e-commerce focus. SQL, Python, Tableau, Google Analytics, A/B Testing. Customer behavior analysis. B.S. Marketing.", "Data Analyst"),
    ("Product Manager with 5 years launching B2B SaaS products. Agile, Scrum, JIRA, SQL, A/B Testing, Communication, Leadership. MBA.", "Product Manager"),
    ("Senior Product Manager driving mobile product strategy. Agile, JIRA, Figma, A/B Testing, SQL, Communication. 8 years experience. MBA.", "Product Manager"),
    ("Product Manager in fintech. Agile, Scrum, SQL, JIRA, A/B Testing, Project Management. Payment products. B.S. Computer Science, MBA.", "Product Manager"),
    ("Associate Product Manager. Agile, JIRA, Figma, SQL, Communication, Problem Solving. User research and roadmap planning. B.A. Business.", "Product Manager"),
    ("Product Manager specializing in AI products. Machine Learning, Agile, JIRA, SQL, A/B Testing, Communication. M.S. Computer Science.", "Product Manager"),
    ("Lead Product Manager managing product portfolio. Agile, Scrum, JIRA, Leadership, Communication, SQL. Cross-team coordination. MBA.", "Product Manager"),
    ("Product Manager in healthcare tech. Agile, JIRA, SQL, Communication, Project Management. HIPAA-compliant products. M.S. Health Informatics.", "Product Manager"),
    ("Product Manager with growth focus. A/B Testing, SQL, Agile, JIRA, Google Analytics, Communication. User acquisition and retention. B.S. Marketing.", "Product Manager"),
    ("Technical Product Manager. Python, SQL, Agile, JIRA, AWS, Communication. API products and developer experience. B.S. Computer Science.", "Product Manager"),
    ("Product Manager launching consumer apps. Figma, Agile, A/B Testing, JIRA, Communication, UX Design. 4 years experience. B.A. Design.", "Product Manager"),
    ("Machine Learning Engineer building production ML systems. Python, TensorFlow, PyTorch, Docker, Kubernetes, AWS, MLOps. 4 years experience. M.S. Computer Science.", "Machine Learning Engineer"),
    ("ML Engineer specializing in NLP pipelines. Python, Natural Language Processing, PyTorch, Spark, Docker, AWS. B.S. Computer Science.", "Machine Learning Engineer"),
    ("Senior ML Engineer deploying models at scale. Python, TensorFlow, Kubernetes, Docker, CI/CD, AWS, Spark. 7 years experience. Ph.D.", "Machine Learning Engineer"),
    ("Machine Learning Engineer in computer vision. Python, Computer Vision, PyTorch, OpenCV, Docker, AWS. Object detection systems. M.S. Computer Science.", "Machine Learning Engineer"),
    ("ML Engineer building recommendation systems. Python, Spark, TensorFlow, SQL, Docker, Kubernetes. Real-time inference. B.S. Computer Science.", "Machine Learning Engineer"),
    ("Machine Learning Engineer with MLOps focus. Python, Docker, Kubernetes, CI/CD, AWS, TensorFlow. Model monitoring and retraining. M.S. Data Science.", "Machine Learning Engineer"),
    ("Junior ML Engineer. Python, Scikit-learn, TensorFlow, SQL, Git, Linux. Model training and evaluation. B.S. Computer Science.", "Machine Learning Engineer"),
    ("ML Engineer in autonomous systems. Python, C++, PyTorch, Computer Vision, ROS, Docker. Sensor fusion. M.S. Robotics.", "Machine Learning Engineer"),
    ("Machine Learning Engineer at research lab. Python, PyTorch, Deep Learning, NLP, Docker. Published research. Ph.D. Machine Learning.", "Machine Learning Engineer"),
    ("ML Engineer building fraud detection. Python, Spark, TensorFlow, SQL, Docker, AWS. Real-time scoring. B.S. Computer Science.", "Machine Learning Engineer"),
    ("DevOps Engineer with 5 years in cloud infrastructure. AWS, Docker, Kubernetes, Terraform, CI/CD, Linux, Python. B.S. Computer Science.", "DevOps Engineer"),
    ("Senior DevOps Engineer building CI/CD pipelines. Jenkins, Git, Docker, Kubernetes, AWS, Terraform, Linux. 8 years experience.", "DevOps Engineer"),
    ("DevOps Engineer specializing in Azure. Azure, Docker, Kubernetes, CI/CD, Terraform, PowerShell, Linux. Cloud migration projects.", "DevOps Engineer"),
    ("Site Reliability Engineer. Kubernetes, Docker, AWS, Prometheus, Grafana, Linux, Python, CI/CD. 99.99% uptime systems. B.S. Computer Science.", "DevOps Engineer"),
    ("DevOps Engineer in fintech. AWS, Docker, Kubernetes, Terraform, CI/CD, Python, Linux. Security and compliance. M.S. Computer Science.", "DevOps Engineer"),
    ("Junior DevOps Engineer. Linux, Docker, Git, AWS, CI/CD, Python, Bash. Infrastructure automation. B.S. Information Technology.", "DevOps Engineer"),
    ("DevOps Engineer building monitoring systems. Prometheus, Grafana, Kubernetes, Docker, AWS, Python. Observability stack. B.S. Computer Science.", "DevOps Engineer"),
    ("Cloud Engineer and DevOps specialist. AWS, GCP, Terraform, Docker, Kubernetes, CI/CD, Linux. Multi-cloud architecture. B.Tech.", "DevOps Engineer"),
    ("DevOps Engineer with security focus. AWS, Docker, Kubernetes, Terraform, CI/CD, Linux, Security. SOC2 compliance. M.S. Cybersecurity.", "DevOps Engineer"),
    ("DevOps Engineer automating deployments. Ansible, Docker, Kubernetes, AWS, CI/CD, Python, Linux. GitOps workflows. B.S. Computer Science.", "DevOps Engineer"),
    ("UX Designer with 4 years creating user-centered designs. Figma, Adobe XD, Wireframing, Prototyping, UI/UX Design, User Research. B.A. Design.", "UX Designer"),
    ("Senior UX Designer leading design systems. Figma, Adobe XD, Prototyping, UI/UX Design, Communication, Leadership. 7 years experience.", "UX Designer"),
    ("UX Designer specializing in mobile apps. Figma, Prototyping, Wireframing, UI/UX Design, User Research, Adobe XD. iOS and Android.", "UX Designer"),
    ("UI/UX Designer in e-commerce. Figma, Adobe XD, Prototyping, Wireframing, A/B Testing, Communication. Conversion-focused design. B.A. Graphic Design.", "UX Designer"),
    ("UX Designer with accessibility focus. Figma, Prototyping, Wireframing, UI/UX Design, User Research. WCAG compliance. M.A. Design.", "UX Designer"),
    ("Product Designer and UX specialist. Figma, Prototyping, Wireframing, UI/UX Design, User Research, Agile. B.F.A. Interaction Design.", "UX Designer"),
    ("Junior UX Designer. Figma, Adobe XD, Wireframing, Prototyping, UI/UX Design. Portfolio of web and mobile projects. B.A. Design.", "UX Designer"),
    ("UX Designer in healthcare. Figma, Prototyping, User Research, Wireframing, UI/UX Design, Communication. Patient portal design.", "UX Designer"),
    ("UX Designer with research background. User Research, Figma, Prototyping, Wireframing, Statistics, UI/UX Design. M.S. HCI.", "UX Designer"),
    ("Lead UX Designer managing design team. Figma, Adobe XD, Leadership, Prototyping, UI/UX Design, Communication. 10 years experience.", "UX Designer"),
]

JOB_DESCRIPTIONS = [
    ("Data Scientist", "Python,Machine Learning,SQL,Statistics,Deep Learning,TensorFlow,Pandas,Scikit-learn,Data Visualization", "Analyze complex datasets, build predictive models, and drive data-informed decisions using ML and statistical methods."),
    ("Software Engineer", "JavaScript,Python,React,Node.js,SQL,Git,Docker,AWS,REST API,Agile", "Design, develop, and maintain scalable software applications and systems."),
    ("Business Analyst", "SQL,Excel,Power BI,Tableau,Agile,JIRA,Communication,Statistics,Project Management", "Bridge business needs and technology solutions through requirements analysis and process improvement."),
    ("Data Analyst", "SQL,Python,Excel,Tableau,Power BI,Statistics,Data Visualization,Pandas", "Transform raw data into actionable insights through analysis, reporting, and visualization."),
    ("Product Manager", "Agile,Scrum,JIRA,SQL,A/B Testing,Communication,Leadership,Figma,Project Management", "Define product vision, roadmap, and strategy while coordinating cross-functional teams."),
    ("Machine Learning Engineer", "Python,TensorFlow,PyTorch,Docker,Kubernetes,AWS,MLOps,Spark,CI/CD", "Build and deploy production ML systems with focus on scalability and reliability."),
    ("DevOps Engineer", "AWS,Docker,Kubernetes,CI/CD,Terraform,Linux,Python,Git,Jenkins", "Automate infrastructure, deployments, and monitoring for reliable software delivery."),
    ("UX Designer", "Figma,Adobe XD,Wireframing,Prototyping,UI/UX Design,User Research,Communication", "Create intuitive user experiences through research, design, and prototyping."),
]


def write_csv(filename, headers, rows):
    path = DATA_DIR / filename
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    print(f"Created {path} ({len(rows)} rows)")


if __name__ == "__main__":
    write_csv("resumes.csv", ["resume_text", "career"], RESUMES)
    write_csv("job_descriptions.csv", ["career", "required_skills", "description"], JOB_DESCRIPTIONS)
