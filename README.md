# Conversios Review Intelligence

A multi-agent review management platform developed during my internship at **Conversios**. The project aims to streamline customer eligibility detection, review request emails, automated follow-ups, customer review analysis, and reply management.

## Project Overview

Conversios Review Intelligence is designed to simplify the review management process for Shopify and WordPress plugins through a structured multi-agent workflow. It combines Python-based backend logic with React-based interfaces and includes human approval stages to maintain control over email communication and review responses.

## Key Features

### 1. Eligibility Agent

Identifies customers eligible to receive review requests based on four approved categories:

- **Product Usage and Activity:** Successfully installed the plugin and used it for at least one month.
- **Milestone Achievers:** Achieved milestones such as 100 tracked conversions.
- **Subscription Lifecycle:** Renewed or upgraded their subscription.
- **Positive Customer Support Experience:** Successfully resolved support tickets, released requested features, or resolved plugin conflicts and glitches.

### 2. Email Agent

Prepares personalised review request emails for eligible customers. Email delivery is integrated with Brevo and includes manual approval and recipient safeguards.

### 3. Follow-up Agent

Manages automated follow-up scheduling according to the following policy:

- Day 0: Initial review request.
- Day 7: First reminder.
- Day 14: Final reminder.

Follow-ups stop when a customer submits a review, the email bounces, the customer opts out, or the campaign is manually stopped.

### 4. Review Analysis Agent

Analyses incoming customer reviews and categorises their sentiment as positive, neutral, or negative.

### 5. Reply Agent

Supports review reply management by preparing responses for human review and approval before publishing.

## Agent Architecture

The system follows a five-agent workflow with human approval stages.

![Agent Architecture](docs/images/agent-architecture.png)

## Team Dashboard

A React-based dashboard provides an interface for monitoring review management activities.

### Dashboard Overview

![Dashboard Overview](docs/images/team-dashboard-overview.png)

### Eligible Customers

![Eligible Customers](docs/images/eligible-customers.png)

### Email Management

![Email Management](docs/images/email-management.png)

### Incoming Reviews

![Incoming Reviews](docs/images/incoming-reviews.png)

### Reply Management

![Reply Management](docs/images/reply-management.png)

## Email Testing

Brevo was integrated to test email delivery using internal test recipients. Manual approval and recipient restrictions were implemented to control sending.

![Email Testing](docs/images/email-test.jpg)

## Technology Stack

| Area | Technologies |
|---|---|
| Backend | Python |
| Frontend | React, JavaScript, Vite |
| Agent Architecture | React Flow |
| Email Integration | Brevo API |
| Testing | Pytest |
| Version Control | Git, GitHub |

## Project Structure

```text
conversios-review-agent/
├── frontend/          # Agent Architecture interface
├── team-dashboard/    # Team Dashboard
├── src/               # Python backend modules
├── tests/             # Automated tests
├── docs/
│   └── images/        # Project screenshots
├── .gitignore
└── README.md
```

## Running the Project Locally

### Prerequisites

- Python 3.12+
- Node.js and npm

### 1. Run the Agent Architecture

```bash
cd frontend
npm install
npm run dev
```

Open: `http://localhost:5173`

### 2. Run the Team Dashboard

Open another terminal:

```bash
cd team-dashboard
npm install
npm run dev
```

Open: `http://localhost:5174`

### 3. Run Backend Tests

From the project root:

```bash
python -m pytest -v
```

**Test Results:** 57 tests passed, including 26 passing subtests.

## Current Project Scope and Limitations

This project is a functional prototype. The Team Dashboard currently uses mock data and is not connected to the live Conversios production database. Brevo email delivery was tested with internal recipients, and sending requires manual approval. Review replies are prepared for human approval rather than automatically published.

Sensitive credentials and environment files are excluded from the repository.

## Author

**Anjaleen Batra**  
B.Tech – Information Technology  
Manipal University Jaipur

[GitHub Repository](https://github.com/anjaleen-batra/conversios-review-intelligence)