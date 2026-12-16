import os
import django
import random
from datetime import date, timedelta
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from tracker.models import Workload, WorkingNote, FollowUpHistory


def run_seed():
    # Clear existing demo rows so script can be re-run cleanly
    Workload.objects.all().delete()

    assignees = ['Alex Morgan', 'Jordan Taylor', 'Taylor Reed', 'Casey Brooks']
    providers = ['Apex Power & Light', 'Metro Water Corp', 'Summit Natural Gas', 'Valley Electric Co-op', 'Cascade Municipal Utilities']
    mgmt_companies = ['Horizon Residential Group', 'Pinnacle Property Mgmt', 'Oakwood Communities', 'Silverline Living']
    statuses = ['New', 'In Progress', 'In Progress', 'Resolved']
    types = ['Type 1', 'Type 2', 'Type 3']
    causes = ['Cause 1', 'Cause 2', 'Cause 3']

    for i in range(1, 21):
        orig_amt = Decimal(random.randint(350, 4800)) + Decimal('0.50')
        status = random.choice(statuses)
        out_amt = Decimal('0.00') if status == 'Resolved' else orig_amt
        created = date.today() - timedelta(days=random.randint(5, 95))
        followup = date.today() + timedelta(days=random.randint(-12, 18))
        analyst = random.choice(assignees)

        exp = Workload.objects.create(
            bill_id=f"BILL-{8400 + i}",
            utility_account_number=f"ACCT-{random.randint(100000, 999999)}",
            utility_provider=random.choice(providers),
            management_company=random.choice(mgmt_companies),
            assignee=analyst,
            status=status,
            creation_date=created,
            workload_type=random.choice(types),
            cause=random.choice(causes),
            original_amount=orig_amt,
            outstanding_amount=out_amt,
            submission_note="Automated variance alert flagged prior cycle billing discrepancy.",
            next_follow_up_date=followup,
            last_action_date=(created + timedelta(days=random.randint(1, 5))) if status != 'New' else None,  # <-- Add this line here
        )

        # Add initial follow-up history entry
        FollowUpHistory.objects.create(
            workload=exp,
            follow_up_date=followup,
            action_note="Initial follow-up scheduled to verify credit on next statement.",
            logged_by=analyst,
        )

        # Add sample working notes on active/resolved records
        if status in ['In Progress', 'Resolved']:
            WorkingNote.objects.create(
                workload=exp,
                author=analyst,
                note_text="Contacted utility billing desk; confirmed credit adjustment queued for next cycle."
            )

    print("Successfully seeded 20 synthetic workload records!")


if __name__ == '__main__':
    run_seed()