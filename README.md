# GPMS — Graduation Project Management System

A full-stack Django web application for managing university graduation projects across three roles: Student, Supervisor, and Coordinator.

---

## Quick Start

```bash
cd c:/Users/Yasir/Documents/programs/gpms
python manage.py runserver
```

Open **http://127.0.0.1:8000** in your browser.

> The server runs only while the terminal is open. Keep that terminal window open in the background. Closing it kills the server.

---

## Accessing from Another Device on the Same Network

```bash
python manage.py runserver 0.0.0.0:8000
```

Then find your local IP:
```bash
ipconfig
```
Look for **IPv4 Address** (e.g. `192.168.1.x`). Anyone on the same WiFi can open `http://192.168.1.x:8000`.

> This does **not** work over the internet — only on the same local network.

---

## Test Accounts

| Role        | Username   | Password    |
|-------------|------------|-------------|
| Coordinator | admin      | admin123    |
| Supervisor  | dr_ahmed   | super123    |
| Supervisor  | dr_sarah   | super123    |
| Supervisor  | dr_omar    | super123    |
| Supervisor  | dr_lina    | super123    |
| Supervisor  | dr_faisal  | super123    |
| Supervisor  | dr_maha    | super123    |
| Student     | kkkkk      | student123  |

---

## Project Structure

```
gpms/
├── core/               # Django settings and root URLs
├── accounts/           # Users, roles, supervisor profiles
├── teams/              # Team creation and membership
├── projects/           # Project proposals, approval, supervision requests
├── milestones/         # Milestones, deliverables, feedback
├── meetings/           # Meeting scheduling, approval, attendance
├── notifications/      # In-app notification system
├── dashboard/          # Role-specific dashboards
├── templates/          # All HTML templates
├── media/              # Uploaded files (deliverables, avatars)
├── db.sqlite3          # SQLite database
└── manage.py
```

---

## Roles & What They Can Do

### Student
- Register and create a team
- Browse supervisor profiles and send a supervision pitch
- Submit a project proposal
- Upload deliverables for milestones
- Schedule meetings (requires supervisor approval)
- View notifications and feedback

### Supervisor
- View and manage assigned projects
- Create milestones with due dates
- Review deliverables and give feedback + scores
- Approve or reject meeting requests from students
- Log attendance after meetings
- Receive and respond to supervision requests from teams

### Coordinator
- Approve or reject submitted project proposals
- Assign supervisors to approved projects
- Manage all users (create supervisor accounts, edit student/supervisor info)
- View all teams, projects, and meetings
- Dashboard with live system-wide stats and at-risk project alerts

---

## Key Features

- **Role-based access control** — every page checks the user's role
- **Supervision requests** — students pitch their idea directly to a supervisor before formal assignment
- **Meeting approval flow** — students schedule, supervisors approve or reject
- **Deliverable versioning** — each upload auto-increments the version number
- **At-risk detection** — projects with overdue milestones are flagged in red on dashboards
- **Notifications** — automatic in-app notifications for every key event (approvals, feedback, meetings, deadlines)
- **Live dashboards** — each role sees real data: progress bars, counts, pending items

---

## Notification Triggers

| Event | Who is notified |
|---|---|
| Student uploads deliverable | Supervisor |
| Supervisor gives feedback | Team members |
| Supervisor creates milestone | Team members |
| Student schedules meeting | Supervisor |
| Supervisor approves meeting | Team members |
| Supervisor rejects meeting | Team members |
| Coordinator approves project | Team members |
| Coordinator rejects project | Team members |
| Coordinator assigns supervisor | Supervisor + Team members |
| Student sends supervision request | Supervisor |
| Supervisor accepts/declines request | Team members |

---

## Tech Stack

- **Backend** — Django 6.0.3, Python
- **Database** — SQLite (development), PostgreSQL-ready
- **Frontend** — Bootstrap 5.3, Font Awesome 6.5
- **File uploads** — Django FileField, served via MEDIA_URL
- **Timezone** — Asia/Riyadh

---

## Common Commands

```bash
# Start the server
python manage.py runserver

# Apply database migrations
python manage.py migrate

# Create a new migration after model changes
python manage.py makemigrations

# Open Django shell (for manual DB operations)
python manage.py shell

# Reset a user's password via shell
python manage.py shell -c "
from accounts.models import User
u = User.objects.get(username='kkkkk')
u.set_password('newpassword')
u.save()
"
```
