# Conversios Review-Generation Prototype

A beginner-friendly Python project that demonstrates how a customer
review-request system could identify eligible customers and prepare
personalized email drafts.

## Current stage: email drafts, local request tracking, and review management

This project contains five synthetic customer records in `data/customers.csv`.
`src/eligibility.py` checks the approved review-request triggers and reports
every match for each customer who has not submitted a review.
`src/email_drafts.py` reuses that eligibility result to create personalized,
unsent review-request email drafts. It matches each eligible customer to their
original CSV row by `customer_id` to get the fictional recipient address.
Each generated draft is recorded locally in `data/review_requests.csv`.
Stage 5 stores dummy received reviews and creates local reply drafts for
human approval in `data/customer_reviews.csv` and
`data/review_reply_drafts.csv`.

All customer records are fictional. The email addresses use the reserved
`.invalid` domain and cannot be used to contact real people.

## Customer data

The CSV has one header row and five data rows. Dates use `YYYY-MM-DD`; the
`install_date` is blank when `plugin_installed` is `false`. Boolean values are
lowercase `true` or `false`.

| Column | Purpose |
|---|---|
| `customer_id` | Fictional customer identifier. |
| `first_name` | Fictional first name used to personalize the email draft. |
| `email` | Fictional address using the reserved `.invalid` domain. |
| `plugin_name` | Conversios plugin associated with the customer record. |
| `plugin_installed` | Whether the customer currently has the plugin installed. |
| `install_date` | Plugin installation date, or blank when the plugin is not installed. |
| `tracked_conversions` | Number of conversions tracked for the customer. |
| `subscription_renewed` | Whether the customer renewed their subscription. |
| `upgraded_to_paid` | Whether the customer upgraded to a paid plan. |
| `returned_after_cancellation` | Whether the customer returned after cancelling. |
| `support_ticket_resolved` | Whether a customer support ticket was resolved. |
| `feature_request_released` | Whether a feature requested by the customer was released. |
| `plugin_issue_fixed` | Whether a plugin issue affecting the customer was fixed. |
| `dashboard_visits_30d` | Number of dashboard visits in the last 30 days. |
| `tutorial_visits_30d` | Number of tutorial visits in the last 30 days. |
| `review_submitted` | Whether the customer has already submitted a review. |

## Eligibility triggers

Customers with `review_submitted` set to `true` are excluded. The remaining
customers are checked against these nine triggers:

**Product usage and activity**

1. Successfully installed the plugin (`plugin_installed` is `true`).
2. Used the plugin for at least one calendar month (`install_date` is at least
   one calendar month before the evaluation date, and the plugin is installed).
3. Frequently visit the dashboard (`dashboard_visits_30d` is 4 or more).

**Milestone achievers**

4. Achieved at least 100 tracked conversions.

**Subscription lifecycle**

5. Subscription renewal or upgrade (`subscription_renewed` or
   `upgraded_to_paid` is `true`).
6. Returned to Conversios after cancelling their subscription.

**Positive customer support experience**

7. Successfully resolved support ticket.
8. Requested feature was developed and released.
9. Reported plugin conflict or glitch was successfully fixed.

All matching triggers are recorded, including multiple matches within one
category. The provisional dashboard threshold is the
`FREQUENT_DASHBOARD_VISITS_THRESHOLD` constant in `src/eligibility.py`.

## Project structure

```text
conversios-review-agent/
├── data/
│   ├── customers.csv
│   ├── review_requests.csv
│   ├── customer_reviews.csv
│   └── review_reply_drafts.csv
├── src/
│   ├── __init__.py
│   ├── eligibility.py
│   ├── email_drafts.py
│   └── review_management.py
├── tests/
│   ├── test_eligibility.py
│   ├── test_email_drafts.py
│   └── test_review_management.py
└── README.md
```

## Requirements

No third-party packages are needed. The project uses Python's standard
library to read the CSV, detect eligibility, and create drafts.

## Running

From the project folder, run the eligibility check with:

```shell
python -m src.eligibility
```

Generate and inspect email drafts in the terminal with:

```shell
python -m src.email_drafts
```

This prints each draft's recipient, subject, and body, then records the
customer ID, request date, matched categories and triggers, and `drafted`
status in `data/review_requests.csv`. Customers with an existing `drafted` or
`sent` record are skipped on later runs. The prototype only creates drafts; it
does not send email or contact any service. The `sent` status is supported for
tracking only and is never set by this project.

Run the tests with:

```shell
python -m unittest discover -s tests
```

The tests cover draft recording and duplicate-request skipping using temporary
tracking CSV files, so they do not modify the project's tracking data.

### Review management

Generate standard-library, rule-based reply drafts from the dummy reviews
with:

```shell
python -m src.review_management
```

The module loads `data/customer_reviews.csv`, validates customer IDs, plugin
names, review IDs, and ratings, and creates replies in
`data/review_reply_drafts.csv`. Reply categories use both the numeric rating
and review text: positive, negative, or mixed/neutral. Every generated reply
has `pending_approval` status. Running the module again does not create
duplicate reply drafts for a review.

The review-management CSV fields are:

- `customer_reviews.csv`: `review_id`, `customer_id`, `plugin_name`,
  `review_date`, `rating`, `review_text`
- `review_reply_drafts.csv`: `reply_id`, `review_id`, `customer_id`,
  `plugin_name`, `suggested_reply`, `reply_status`

Ratings must be whole numbers from 1 to 5. Review dates must use exact
`YYYY-MM-DD` format. Reply IDs must be unique. Reply statuses are validated
against `pending_approval`, `approved`, and `rejected`; surrounding whitespace
and letter casing are normalized before validation. Reply drafts are local
records only; this stage does not send or publish replies.

### Manual reply approval

Run the review-management module and choose a pending `reply_id` when prompted:

```shell
python -m src.review_management
```

Enter `approved` or `rejected` at the decision prompt. The selected draft's
status is updated locally in `data/review_reply_drafts.csv`. Invalid reply IDs,
unknown decisions, and drafts that are already approved or rejected are
handled without sending or publishing anything. Only drafts with
`pending_approval` status can be processed.

## Safety and scope

- Use dummy data only.
- Do not connect this prototype to real databases, APIs, or email services.
- Drafts are generated locally for inspection only; no emails are sent.
- Review reply drafts are generated locally for human approval; no replies are
  sent or published.
- Keep each stage small and understandable for Python beginners.
- Do not use an agent framework such as LangChain or CrewAI.
