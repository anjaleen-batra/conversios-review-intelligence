# Conversios Review Intelligence

An AI-powered review management and automation platform designed to streamline customer review generation, review analysis, follow-ups, and reply management.

## Overview

Conversios Review Intelligence is a multi-agent system developed during an internship project at Conversios. It demonstrates how customer experiences and product engagement can be used to identify eligible customers, prepare personalised review requests, manage follow-ups, analyse incoming reviews, and generate suggested replies.

The project includes an Agent Architecture interface and a separate Team Dashboard for monitoring review-management activities.

## Key Features

- **Eligibility Agent:** Identifies customers based on approved product usage, milestones, subscription lifecycle, and positive customer support experiences.
- **Email Agent:** Generates personalised review-request emails and supports controlled email sending through Brevo with manual approval.
- **Follow-up Agent:** Manages the review-request reminder sequence on Day 0, Day 7, and Day 14, with appropriate stop conditions.
- **Review Analysis Agent:** Analyses incoming reviews and classifies them as positive, neutral, or negative.
- **Reply Agent:** Generates suggested review replies for human approval before publishing.

## Eligibility Categories

The system uses four categories and seven approved triggers:

1. Product Usage and Activity
2. Milestone Achievers
3. Subscription Lifecycle
4. Positive Customer Support Experience

## Project Interfaces

### Agent Architecture

The Agent Architecture interface visualises the workflow and interaction between the different agents, including human approval stages.

![Agent Architecture](docs/images/agent-architecture.png)

### Team Dashboard

The Team Dashboard provides an overview of eligible customers, email campaigns, incoming reviews, and reply management.

![Team Dashboard](docs/images/team-dashboard.png)

### Email Testing

Email delivery was tested using Brevo with internal test recipients and manual sending approval.

![Email Testing](docs/images/email-test.png)

## Technology Stack

- **Backend:** Python
- **Frontend:** React.js
- **Build Tool:** Vite
- **Agent Workflow Visualisation:** React Flow
- **Email Integration:** Brevo API
- **Testing:** Pytest
- **Version Control:** Git and GitHub

## Project Structure

```text
conversios-review-intelligence/
├── frontend/                 # Agent Architecture interface
├── team-dashboard/           # Team Dashboard interface
├── src/                      # Python backend modules
├── tests/                    # Automated test suite
├── .gitignore
└── README.md
```

## Running the Project Locally

### Prerequisites

- Python 3.12 or later
- Node.js and npm

### 1. Clone the repository

```bash
git clone https://github.com/anjaleen-batra/conversios-review-intelligence.git
cd conversios-review-intelligence
```

### 2. Run Agent Architecture

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

### 3. Run Team Dashboard

Open another terminal:

```bash
cd team-dashboard
npm install
npm run dev
```

Open `http://localhost:5174`.

### 4. Run automated tests

From the project root:

```bash
python -m pip install pytest
python -m pytest -v
```

## Testing

The project includes automated tests covering eligibility detection, email draft generation, Brevo sending safeguards, follow-up scheduling, review management, and reply approval workflows.

At the time of this release, all 57 tests and 26 parameterised subtests passed.

## Current Scope and Limitations

- The Team Dashboard currently uses mock data for demonstration.
- Live integration with the company's production database has not been implemented.
- Email sending was tested with internal test recipients through Brevo and manual approval.
- Review replies are prepared for human approval; automated public publishing is not implemented.
- API credentials and environment-specific configuration are not included in this repository.

## Author

**Anjaleen Batra**  
B.Tech – Information Technology  
Manipal University Jaipur

GitHub: https://github.com/anjaleen-batra