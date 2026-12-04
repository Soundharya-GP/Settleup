# SettleUp – Group Expense Splitting Backend

A Splitwise-style REST API for splitting group expenses, built with **Python, Flask and MySQL**.
Add friends to a group, log who paid for what, split it equally, by exact amounts or by percentage, and see who owes whom.

> 🚧 **Status:** In progress. Core expense splitting, balances and the settle-up algorithm are done. See the [Roadmap](#roadmap).

---

## Features

- **Users** – register with hashed passwords (Werkzeug), fetch one or all users
- **Groups & members** – create groups and add members (many-to-many link table, duplicate members blocked)
- **Expenses with 3 split types**
  - `equal` – split evenly; leftover paise handed out one by one so the total always matches
  - `exact` – each member's share given directly; must add up to the total
  - `percentage` – whole-number percentages that must add up to 100
- **Money stored as integer paise** – no floating-point errors (₹100.50 is stored as `10050`)
- **Atomic writes** – an expense, its splits and its activity log are saved in one database transaction
- **Balances** – each member's paid, owed and net amount, calculated with SQL `GROUP BY` / `SUM`
- **Activity feed** – a timeline of what happened in the group
- **Category summary** – total spend per category (food, travel, etc.)
- **Settle-up algorithm** – reduces a group's debts to at most n−1 payments using a greedy, heap-based approach

## Tech stack

| Layer | Tech |
|---|---|
| Language | Python 3 |
| Framework | Flask (Blueprints, app factory) |
| Database | MySQL with Flask-SQLAlchemy (ORM) + PyMySQL |
| Config | python-dotenv (`.env`) |
| Security | Werkzeug password hashing |

## Architecture

Every request goes through three layers, each with one job:

```
Client (Postman)
   ↓
routes/        → reads the request, validates input, returns JSON + status code
   ↓
services/      → business rules (who can pay, how to split, error checks)
   ↓
repositories/  → talks to the database only
   ↓
MySQL
```

```
app/
├── __init__.py          # create_app() – app factory, registers blueprints
├── config.py            # reads DB settings from .env
├── extensions.py        # SQLAlchemy instance
├── models/              # User, Group, GroupMember, Expense, ExpenseSplit, Activity
├── repositories/        # database queries
├── services/            # business logic, split_calculator.py, settle_up.py
├── routes/              # API endpoints (Flask Blueprints)
└── utils/money.py       # paise ↔ rupees formatting
```

## API endpoints

| Method | Endpoint | Description | Success |
|---|---|---|---|
| GET | `/api/health` | Health check | 200 |
| POST | `/api/users/register` | Register a user | 201 |
| GET | `/api/users` | List users | 200 |
| GET | `/api/users/<id>` | Get one user | 200 |
| POST | `/api/groups` | Create a group | 201 |
| GET | `/api/groups/<id>` | Get group with members | 200 |
| POST | `/api/groups/<id>/members` | Add a member | 201 |
| POST | `/api/groups/<id>/expenses` | Add an expense | 201 |
| GET | `/api/groups/<id>/expenses` | List group expenses | 200 |
| GET | `/api/groups/<id>/balances` | Net balance per member | 200 |
| GET | `/api/groups/<id>/activity` | Group activity feed | 200 |
| GET | `/api/groups/<id>/summary` | Spend by category | 200 |

**Errors** are returned as JSON, e.g. `{"error": "User not found"}`:
`400` invalid input · `404` not found · `409` duplicate (email already registered, already a member)

### Example: add an expense (percentage split)

`POST /api/groups/1/expenses`
```json
{
  "paid_by": 1,
  "description": "Dinner",
  "amount_paise": 120000,
  "category": "food",
  "split_type": "percentage",
  "splits": [
    { "user_id": 1, "percent": 50 },
    { "user_id": 2, "percent": 30 },
    { "user_id": 3, "percent": 20 }
  ]
}
```
For `exact` splits, use `{ "user_id": 2, "share_paise": 40000 }`. For `equal`, leave out `splits`.

## Settle-up algorithm

Input: each member's net balance in paise (positive = gets money back, negative = owes).

1. Put creditors in one max-heap and debtors in another.
2. Take the biggest creditor and the biggest debtor.
3. The debtor pays the smaller of the two amounts.
4. Push back whoever still has money left.
5. Repeat until everyone is settled.

Result: at most **n − 1** payments for n people. Time complexity: **O(n log n)**.
Example: balances `{A: +300, B: −100, C: −200}` → `C pays A 200`, `B pays A 100`.

## Run locally

```bash
git clone https://github.com/Soundharya-GP/Settleup.git
cd Settleup
python -m venv venv
venv\Scripts\activate          # Windows  (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

Create a MySQL database (e.g. `CREATE DATABASE settleup_db;`) and a `.env` file in the project root:

```
DB_USER=your_mysql_user
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=settleup_db
```

Start the server (tables are created automatically):

```bash
python run.py
```

The API runs at `http://127.0.0.1:5000`.

## Roadmap

- [ ] Settle-up API endpoint using the algorithm
- [ ] Record settlements with idempotency keys (no double payments)
- [ ] JWT login and route protection (401/403)
- [ ] Unit tests with pytest
- [ ] Swagger API docs
- [ ] UPI payment link + QR code for each settlement
- [ ] Web UI and live deployment
