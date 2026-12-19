# PromiseKeeper AI 🤝

### An AI-Powered Customer Support and Promise Management System

PromiseKeeper AI is a smart customer support platform designed to make customer service more reliable, transparent, and efficient.

In many businesses, customers contact support teams about delayed orders, refunds, complaints, and unresolved issues. Sometimes, support agents make promises to customers, but those promises are not properly tracked or followed up on.

PromiseKeeper AI aims to solve this problem by helping businesses manage customer requests, track commitments, and provide more personalized support using AI.

## 🚀 Project Overview

PromiseKeeper AI brings customer support operations and AI-powered assistance together in one platform.

The system helps support teams:
- Manage customer information and support requests.
- Track orders, refunds, and customer complaints.
- Record promises made to customers.
- Monitor pending commitments and their status.
- Maintain customer interaction history.
- Provide context-aware responses using AI and memory.

Our goal is simple: **Make sure every customer promise is remembered, tracked, and fulfilled.**

## ✨ Key Features

- **Customer Management:** Maintain customer details and relevant information.
- **Support Request Management:** Handle customer queries, complaints, and service requests.
- **Promise Tracking:** Record commitments made to customers and monitor their status.
- **Order and Refund Tracking:** Keep track of order-related issues and refund requests.
- **AI-Powered Assistance:** Generate helpful responses for customer queries.
- **Customer Memory:** Use past interactions to provide more relevant and personalized support.
- **Interaction History:** Maintain records of customer conversations and updates.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core application development |
| FastAPI | Backend API development |
| SQLite | Database |
| SQLAlchemy | Database operations |
| Pydantic | Data validation |
| Groq | AI response generation |
| Hindsight | Customer memory and retrieval |
| Uvicorn | Running the FastAPI application |
| Git & GitHub | Version control and collaboration |

## 📂 Project Structure

The project is organized into separate modules to keep the code manageable and easy to maintain.

```text
PromiseKeeper-AI/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── routes/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   │
│   ├── requirements.txt
│   └── .env
│
├── customer-support-agent/
│   ├── support_agent.py
│   ├── setup_memory.py
│   ├── requirements.txt
│   └── .gitignore
│
├── README.md
└── .gitignore
```

*Note: This is the intended logical structure. Update the tree to match the actual folders and files in the repository.*

## ⚙️ Getting Started

Follow these steps to run the project locally.

### 1. Clone the Repository

```bash
git clone https://github.com/24nn1a4456-ai/promise-keeper.git
```

```bash
cd promise-keeper
```

### 2. Set Up the Backend

Navigate to the backend folder:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install the required packages:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the backend directory and add the required API credentials and configuration.

```env
DATABASE_URL=sqlite:///./promisekeeper.db
GROQ_API_KEY=your_groq_api_key
HINDSIGHT_API_KEY=your_hindsight_api_key
HINDSIGHT_BASE_URL=your_hindsight_base_url
```

Do not upload API keys or other sensitive credentials to GitHub.

### 4. Run the Backend

```bash
python -m uvicorn app.main:app --reload
```

Once the server starts, open:

- API Documentation: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

### 5. Set Up the Customer Support Agent

Open another terminal and navigate to the agent folder:

```bash
cd customer-support-agent
```

Create and activate a virtual environment, then install its dependencies:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Configure the required Hindsight credentials before running the scripts.

Initialize the memory setup:

```bash
python setup_memory.py
```

Run the customer support agent:

```bash
python support_agent.py
```

## 🔄 How It Works

The general workflow of PromiseKeeper AI is:

1. A customer submits a query or support request.
2. The system identifies the customer and understands the issue.
3. Relevant customer information and previous interactions can be retrieved.
4. The AI assists in generating a suitable response.
5. Customer requests and commitments can be tracked.
6. Support teams can follow up on pending issues and promises.

## 🔐 Security

- API keys are stored in environment variables.
- Sensitive configuration files are excluded from version control.
- Customer information should be handled securely.
- Access to customer data should be controlled appropriately.

## 🔮 Future Improvements

We plan to improve PromiseKeeper AI with:
- A user-friendly dashboard for support teams.
- Real-time tracking of customer commitments.
- Automated reminders for pending promises.
- Improved AI-based response recommendations.
- Better reporting and customer support analytics.

## 👥 Team Project

PromiseKeeper AI is developed collaboratively, with different parts of the application handled by team members.

We use GitHub for source-code management, collaboration, and integrating individual contributions.

## 🎯 Our Goal

We want to build a customer support system that goes beyond simply answering questions. PromiseKeeper AI focuses on remembering customer interactions, keeping track of commitments, and helping businesses build better relationships with their customers.

**Because a promise made to a customer should never be forgotten.**
