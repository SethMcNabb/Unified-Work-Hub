# Overview

WorkloadOS is a server-rendered web app prototype for organizing utility billing discrepancies in one workspace. It brings record tracking, work notes, follow-up scheduling, and team summaries together instead of spreading that information across separate spreadsheets. I built it to develop my skills with Django, relational data, and interactive web applications. The app uses synthetic sample data; do not enter real company or account information.

To run the app locally, install Python 3, then from the project directory run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install Django
python manage.py migrate
python manage.py runserver
```

On Windows, activate the virtual environment with `.venv\Scripts\activate`. Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) to view the queue page. Stop the server with `Ctrl+C`.

To load optional demo records, run `python seed_data.py` after migrating. **This script deletes existing `Workload` records and their related notes and follow-up history before creating new synthetic data. Use it only with a demo database.**

**Software Demo Video:** (https://youtu.be/Vvqaxe2Xq_Q)

# Web Pages

- **Queue (`/`)** — Displays workload records and summary totals. Search, assignee, status, and sorting options help find records. Browser-side quick search, column filters, and sorting update the rows and recalculate totals for the visible records. Select **Open** on a row to go to its detail page.
- **Workload detail (`/workload/<id>/`)** — Displays one workload's metadata, working notes, and follow-up history. Forms let the user add a note, schedule a follow-up, or update the status and outstanding amount. Submitting a form saves the change and returns to the detail page. Use **Back to Queue** to return.
- **Performance & Goals (`/summary/`)** — Displays database-generated totals grouped by assignee and discrepancy type. Use the navigation bar to switch between the summary and queue pages.

# Development Environment

I developed the app in Visual Studio Code using Python 3 and Django. Django URL routes direct requests to Python views, which use the Django ORM to read and update the SQLite database. The views pass data to Django templates to generate HTML pages.

The main `Workload` model stores each discrepancy record. `WorkingNote` and `FollowUpHistory` are related models, allowing each workload to have multiple notes and follow-up entries. Detail-page forms send POST requests; adding a note or updating a record updates its last-action date, while scheduling a follow-up updates the next follow-up date and saves a history entry.

The frontend uses Django templates, custom CSS, Bootstrap 5.3.3, and JavaScript. JavaScript provides the queue's interactive table controls and the dark/light theme toggle. The theme preference is saved in browser storage. Bootstrap and font resources are loaded from external CDNs.

# Useful Websites

- [Django documentation](https://docs.djangoproject.com/)
- [Django tutorial](https://docs.djangoproject.com/en/stable/intro/tutorial01/)
- [Bootstrap 5.3 documentation](https://getbootstrap.com/docs/5.3/)
- [MDN JavaScript guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
- [SQLite documentation](https://www.sqlite.org/docs.html)

# Future Work

- Implement the Support Request form so requests are validated and saved.
- Add automated tests for queue filtering and detail-page update workflows.
- Add application login and permissions before using the app with non-demo data.
- Configure deployment settings separately from local development settings.
# Unified-Work-Hub
