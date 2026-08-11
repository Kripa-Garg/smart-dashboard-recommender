# 🚀 VizAI Dashboard Studio

VizAI Dashboard Studio is an AI-powered dashboard recommendation system that automatically analyzes datasets and generates meaningful visualizations through an interactive Streamlit dashboard.

The project is designed to simplify exploratory data analysis by helping users quickly understand relationships, trends, and patterns in their data without manually selecting charts. It acts like a smart BI assistant that recommends suitable visualizations based on the uploaded dataset.

🔗 **Live App:** https://smart-dashboard-recommender-as94ubuwjurechhc4jgqen.streamlit.app/

---

## ✨ Features

* 📂 Upload CSV datasets directly through the web interface
* 📊 Automatic chart recommendation system
* 🧠 Correlation and relationship analysis between variables
* 📈 Dynamic visualization generation using Seaborn and Matplotlib
* 🎨 Interactive and responsive dashboard UI built with Streamlit
* ⚡ Smart filtering to remove duplicate or redundant charts
* 📌 Insight-based chart recommendations with explanations
* 🖥️ Clean dashboard-style layout with modern UI design

---

## 🛠️ Technologies Used

| Technology   | Purpose                                   |
| ------------ | ----------------------------------------- |
| Python       | Core programming language                 |
| Streamlit    | Frontend dashboard interface              |
| Pandas       | Data preprocessing and analysis           |
| Seaborn      | Statistical data visualization            |
| Matplotlib   | Chart rendering                           |
| NumPy        | Numerical operations                      |
| Git & GitHub | Version control and repository management |

---

## 📂 Project Structure

```bash id="3p25vk"
smart-dashboard-recommender/
│
├── app.py
├── requirements.txt
├── README.md
│
├── chart_engine/
│   ├── recommender.py
│   └── visualization_generator.py
│
├── data_engine/
│   ├── analyzer.py
│   └── data_loader.py
│
├── data/
│   └── sample datasets
│
├── static/
│   └── generated charts
│
└── .gitignore
```

---

## ⚙️ System Workflow

1. User uploads a CSV dataset
2. The system analyzes numerical and categorical columns
3. Relationships and correlations are detected
4. The recommendation engine suggests suitable charts
5. Visualizations are generated dynamically
6. Results are displayed in a structured dashboard layout

---

## 📊 Supported Visualizations

* Scatter Plot
* Regression Plot
* Histogram
* Bar Chart
* Line Chart

The recommendation engine prioritizes meaningful visualizations and removes repetitive charts for a cleaner dashboard experience.

---

## ▶️ Run the Project

Install dependencies:

```bash id="ojzx8x"
pip install -r requirements.txt
```

Run the Streamlit application:

```bash id="3m1ch4"
streamlit run app.py
```

---

## 👥 Team Contributions

### Member 1

* Data preprocessing and analysis

### Member 2

* Chart recommendation engine

### Member 3

* Visualization generation module

### Member 4

* Frontend dashboard development
* Streamlit integration
* UI/UX improvements
* Module integration and debugging

---

## 📌 Future Improvements

* Machine learning–based recommendation engine
* Dashboard export as PDF/image
* Real-time analytics support
* Database connectivity
* Chat with data functionality
* Advanced dashboard customization

---

## 🎓 Academic Purpose

This project was developed as part of a Data Visualization mini project to demonstrate concepts related to:

* Exploratory Data Analysis
* Dashboard Design
* Data Visualization
* Recommendation Systems
* Interactive Web Applications using Python
