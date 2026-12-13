# 💰 MoneyMorph – AI-Based Financial Advisory Platform

MoneyMorph is an AI-powered financial advisory platform designed to help users explore investment opportunities and create personalized investment allocation strategies based on their age, investment amount, investment duration, and risk tolerance.

The platform combines financial planning logic with an AI-powered chatbot to make investment concepts easier to understand.

## 🚀 Key Features

- **User Authentication:** Secure registration and login.
- **Investment Planner:** Create personalized lump-sum investment plans.
- **Risk Profiling:** Supports Conservative, Moderate, and Aggressive risk preferences.
- **Smart Asset Allocation:** Provides investment distribution across selected asset categories.
- **Mutual Fund Selection:** Supports automatic recommendations and manual fund selection.
- **Stock Selection:** Provides automatic and manual stock category options.
- **Allocation Preview:** Displays investment percentages, allocated amounts, projected future values, and real values.
- **AI Chatbot:** Answers financial questions using a knowledge-based retrieval system.
- **Financial Knowledge Base:** Includes information about mutual funds, stocks, fixed deposits, inflation, and market trends.

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Backend | Python, Django |
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Database | SQLite |
| AI Integration | Google Gemini API |
| AI Chatbot | Retrieval-Augmented Generation (RAG) |
| Data Processing | Python |

## 🏗️ Project Structure

```text
MoneyMorph/
│
├── ai_integration/
├── chatbot/
│   ├── knowledge_base/
│   ├── utils/
│   └── vector_store/
│
├── core/
│   ├── templates/
│   ├── migrations/
│   └── tests/
│
├── moneymorph/
├── manage.py
├── requirements.txt
├── .env.example
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/srushtipatil08/MoneyMorph.git
cd MoneyMorph
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file using `.env.example` and configure the required environment variables, including your Gemini API key.

Never upload your actual API key or `.env` file to GitHub.

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Run the development server

```bash
python manage.py runserver
```

Open your browser:

```text
http://127.0.0.1:8000/
```

## 🤖 AI Chatbot Architecture

MoneyMorph incorporates a Retrieval-Augmented Generation (RAG) approach.

1. User submits a financial query.
2. The system processes the query.
3. Relevant information is retrieved from the financial knowledge base.
4. Retrieved context is passed to the Gemini API.
5. The chatbot generates a context-aware response.

## 🎯 Project Objective

The main objective of MoneyMorph is to simplify investment planning by combining personalized asset allocation, financial knowledge retrieval, and AI-powered conversational assistance in one platform.

## 🔮 Future Enhancements

- Live market data integration.
- Advanced portfolio tracking.
- Interactive investment analytics.
- Improved financial recommendation models.
- Real-time investment performance monitoring.

## 👩‍💻 Developer

**Srushti Nitin Patil**

AI & Data Science Engineering

## 📸 Application Screenshots

### 1. MoneyMorph Dashboard
![Dashboard](Screenshot%202026-05-14%20222822.png)

### 2. Investment Planner
![Investment Planner](Screenshot%202026-05-14%20224829.png)

### 3. Investment Allocation
![Investment Allocation](Screenshot%202026-05-18%20205053.png)

### 4. Additional Application Interface
![Application Interface](Screenshot%202026-05-18%20220010.png)

GitHub: [@srushtipatil08](https://github.com/srushtipatil08)

---

*MoneyMorph – Making Investment Planning Smarter with AI.*
