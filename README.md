# 🌐 AI Health Companion

### Your Personal AI-Powered Health & Wellness Assistant

🌐 **Live Website:** https://ai-health-companion-am-healthbot.streamlit.app/

AI Health Companion is an AI-powered health and wellness application designed to help users make better lifestyle decisions through personalized nutrition planning, food analysis, health insights, workout recommendations, and progress tracking.

The application combines **Google Gemini AI, Python Streamlit, and Spring Boot** to deliver an interactive and personalized health management experience.

---

## ✨ Features

### 🔐 1. User Authentication
- User registration and login.
- Secure password hashing using BCrypt.
- Session-based authentication.
- Logout functionality.
- User-specific health progress management.

### 🍽️ 2. AI Personalized Meal Planner
- Generates personalized 7-day Indian meal plans.
- Considers health goals and dietary preferences.
- Takes medical conditions into consideration.
- Respects dietary restrictions such as vegetarian, dairy-free, oil-free, and sugar-free diets.
- Provides estimated calories and protein information.
- Generates downloadable PDF meal plans.

### 🔍 3. AI Food Analyzer
- Upload food images.
- Identifies visible food items using Google Gemini AI.
- Estimates calories, protein, carbohydrates, and fats.
- Provides nutritional information and health insights.
- Suggests practical dietary improvements.

### 🧠 4. AI Health Insights
- Ask health and nutrition-related questions.
- Receive AI-generated explanations.
- Get personalized recommendations based on your health profile.
- Learn about healthy lifestyle habits and precautions.

### 🏋️ 5. AI Workout Planner
- Generates personalized 7-day workout plans.
- Supports beginner, intermediate, and advanced fitness levels.
- Supports home and gym workouts.
- Considers available fitness equipment.
- Provides exercises, sets, repetitions, and rest intervals.
- Allows workout plans to be downloaded as PDFs.

### 📈 6. Health Progress Tracker
- Record daily body weight.
- Track daily calorie intake.
- Record workout completion.
- Save progress to the backend database.
- View progress history.
- Visualize weight and calorie trends.
- Calculate workout consistency.

---

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Frontend | Python, Streamlit |
| Backend | Java, Spring Boot |
| AI Integration | Google Gemini API |
| Database | MySQL |
| ORM | Spring Data JPA, Hibernate |
| Authentication | Spring Security, BCrypt, HTTP Sessions |
| API Communication | REST APIs, Requests |
| Data Analysis | Pandas |
| Visualization | Matplotlib, Streamlit Charts |
| Image Processing | Pillow |
| PDF Generation | ReportLab |
| Configuration | Python-dotenv |
| Deployment | Render |
| Version Control | Git, GitHub |

---

## 🏗️ Project Architecture

The application follows a frontend-backend architecture.

```text
              USER
                |
                v
       STREAMLIT FRONTEND
          (Python)
                |
        REST API Requests
                |
                v
       SPRING BOOT BACKEND
             (Java)
                |
        Spring Data JPA
                |
                v
            MySQL
               

       GOOGLE GEMINI AI
                |
                v
     AI HEALTH FEATURES
   - Meal Planning
   - Food Analysis
   - Health Insights
   - Workout Planning
```

---

## 📂 Project Structure

```text
AI-Health-Companion/
│
├── ai-health-backend/
│   ├── src/
│   │   ├── main/
│   │   │   ├── java/
│   │   │   │   └── org/example/aihealthbackend/
│   │   │   │       ├── config/
│   │   │   │       ├── controller/
│   │   │   │       ├── entity/
│   │   │   │       ├── repository/
│   │   │   │       └── service/
│   │   │   └── resources/
│   │   │       └── application.properties
│   │   └── test/
│   ├── Dockerfile
│   └── pom.xml
│
├── nutrition1.py
├── health_features.py
├── requirements.txt
├── .env
└── README.md
```

---

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Ayon007-glitch/AI-Health-Companion.git
```

```bash
cd AI-Health-Companion
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd ai-health-backend
```

Build the Spring Boot application:

```bash
.\mvnw.cmd clean package -DskipTests
```

Run the backend:

```bash
java -jar target/ai-health-backend-0.0.1-SNAPSHOT.jar
```

Configure your MySQL database connection in `application.properties` before running the backend.

### 3. Frontend Setup

Install Python dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_gemini_api_key
JAVA_API_URL=http://localhost:8080
```

Configure the application to use your backend API URL.

Run Streamlit:

```bash
streamlit run nutrition1.py
```

Open the local application in your browser at:

```text
http://localhost:8501
```

---

## 🔑 Environment Variables

Configure the following environment variables for deployment.

| Variable | Description |
|---|---|
| GOOGLE_API_KEY | Google Gemini API key |
| JAVA_API_URL | Deployed Spring Boot backend URL |
| Database URL | MySQL JDBC connection URL |
| Database Username | MySQL database username |
| Database Password | MySQL database password |

**Important:** Never upload API keys, database passwords, or other sensitive credentials to GitHub.

---

## ☁️ Deployment

The project is deployed using Render.

- **Frontend:** Streamlit application.
- **Backend:** Spring Boot REST API.
- **Database:** MySQL.

The frontend communicates with the deployed backend through REST API endpoints.

### Live Application

**Backend API:**

https://ai-health-backend-exe2.onrender.com/

The frontend deployment URL can be added here after publishing or updating the application.

---

## 🔒 Security

- BCrypt password hashing.
- Session-based user authentication.
- Backend API communication.
- Environment-based secret configuration.
- Database-backed user and progress information.

---

## 🎯 Project Objective

The main objective of AI Health Companion is to make personalized health and wellness guidance more accessible through artificial intelligence.

It combines nutrition assistance, food recognition, fitness planning, and progress monitoring into a single application.

The project demonstrates the integration of modern AI technologies with full-stack application development.

---

## 🚀 Future Enhancements

- Personalized health dashboards.
- Advanced nutrition analytics.
- Health report generation.
- Improved progress visualization.
- Personalized recommendations based on historical progress.
- Integration with wearable fitness devices.
- Enhanced user profile management.

---

## ⚠️ Disclaimer

AI Health Companion is an educational and wellness-support application. AI-generated information is not a substitute for professional medical advice, diagnosis, or treatment. Always consult a qualified healthcare professional for medical concerns.

---

## 👨‍💻 Author

**Ayon Mondal**

GitHub: https://github.com/Ayon007-glitch

Project: [AI Health Companion](https://github.com/Ayon007-glitch/AI-Health-Companion)

---

⭐ If you find this project interesting, consider giving the repository a star!
