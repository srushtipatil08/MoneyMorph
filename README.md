# MoneyMorph – AI-Based Financial Advisory & Portfolio Allocation System

<p align="center">
  **An AI-assisted financial advisory platform designed to help beginner investors understand financial planning, risk profiling, and portfolio allocation.**
</p>

---

## 📌 About the Project

MoneyMorph is a Django-based web application that helps beginner investors make more informed financial planning decisions.

The platform analyses users' financial goals, income profiles, and risk tolerance to generate structured, rule-based investment allocation plans. It also integrates Google's Gemini API to provide conversational financial assistance through an AI chatbot.

The primary objective is to simplify financial concepts and make investment planning more accessible to beginners.

## 🎯 Problem Statement

Many beginner investors face difficulties because of:

- Lack of financial knowledge and investment awareness.
- Difficulty understanding different investment options.
- No personalized portfolio allocation based on risk tolerance.
- Uncertainty when making financial planning decisions.

MoneyMorph aims to address these challenges through a simple, interactive financial advisory platform.

## ✨ Key Features

### 1. Risk Profiling
- Collects user financial information and investment preferences.
- Evaluates individual risk tolerance.
- Categorizes users into Conservative, Moderate, and Aggressive profiles.

### 2. Investment Allocation
- Generates structured investment allocation plans.
- Uses deterministic, rule-based allocation logic.
- Considers financial goals and user risk profiles.

### 3. AI Financial Advisor Chatbot
- Integrates Google Gemini API.
- Answers financial queries through a conversational interface.
- Provides assistance with financial concepts and portfolio planning.

### 4. Interactive Dashboard
- Provides a centralized view of financial planning information.
- Displays personalized investment information.
- Helps users understand their portfolio allocation.

### 5. Financial Education
- Provides beginner-friendly financial knowledge.
- Covers topics such as mutual funds, fixed deposits, inflation, stocks, and market trends.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Django | Web framework |
| SQLite | Database |
| HTML5 | Web structure |
| CSS3 / Bootstrap | UI and styling |
| JavaScript | Frontend interactivity |
| Google Gemini API | AI chatbot integration |

## 🏗️ System Architecture

```text
             USER
               |
               v
        WEB APPLICATION
         HTML / CSS
       Bootstrap / JS
               |
               v
        DJANGO BACKEND
        Python / Django
               |
       +-------+-------+
       |       |
