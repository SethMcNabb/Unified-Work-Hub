from django.db import models
from django.utils import timezone


class Workload(models.Model):
    """
    Master table representing an individual billing discrepancy / workload record.
    Replaces legacy flat spreadsheets with a normalized relational structure.
    """
    STATUS_CHOICES = [
        ('New', 'New'),
        ('In Progress', 'In Progress'),
        ('Resolved', 'Resolved'),
    ]

    TYPE_CHOICES = [
        ('Type 1', 'Type 1 - Overbilling'),
        ('Type 2', 'Type 2 - Duplicate Charge'),
        ('Type 3', 'Type 3 - Unapplied Credit'),
    ]

    CAUSE_CHOICES = [
        ('Cause 1', 'Cause 1 - Provider Rate Error'),
        ('Cause 2', 'Cause 2 - Meter Read Discrepancy'),
        ('Cause 3', 'Cause 3 - Account Transfer Delay'),
    ]

    # Core Identifiers
    bill_id = models.CharField(max_length=50, unique=True, verbose_name="Internal Bill ID")
    utility_account_number = models.CharField(max_length=100)
    utility_provider = models.CharField(max_length=150)
    management_company = models.CharField(max_length=150)

    # Workflow & Ownership
    assignee = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='New')
    creation_date = models.DateField(default=timezone.now)

    # Categorization
    workload_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='Type 1')
    cause = models.CharField(max_length=20, choices=CAUSE_CHOICES, default='Cause 1')

    # Financial Tracking
    original_amount = models.DecimalField(max_digits=12, decimal_places=2)
    outstanding_amount = models.DecimalField(max_digits=12, decimal_places=2)

    # Initial Context & Active Next Action Date
    submission_note = models.TextField(blank=True)
    next_follow_up_date = models.DateField(null=True, blank=True)
    last_action_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.bill_id} - {self.utility_provider} (${self.outstanding_amount})"

    @property
    def is_overdue(self):
        """Returns True if the active follow-up date is in the past and record is not resolved."""
        if self.next_follow_up_date and self.status != 'Resolved':
            return self.next_follow_up_date < timezone.now().date()
        return False

    @property
    def latest_note(self):
        """Fetches the most recent working note for display in the main spreadsheet grid."""
        return self.working_notes.order_by('-created_at').first()

    @property
    def latest_followup_note(self):
        """Fetches the action note from the most recently logged follow-up schedule."""
        latest_fu = self.follow_up_history.order_by('-logged_at').first()
        return latest_fu.action_note if latest_fu and latest_fu.action_note else ""


class WorkingNote(models.Model):
    """
    Child table storing multiple timestamped working notes per workload.
    """
    workload = models.ForeignKey(Workload, on_delete=models.CASCADE, related_name='working_notes')
    author = models.CharField(max_length=100)
    note_text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Note on {self.workload.bill_id} by {self.author}"


class FollowUpHistory(models.Model):
    """
    Child table tracking every historical follow-up date vs. next action date logged.
    """
    workload = models.ForeignKey(Workload, on_delete=models.CASCADE, related_name='follow_up_history')
    follow_up_date = models.DateField()
    action_note = models.CharField(max_length=255, blank=True)
    logged_by = models.CharField(max_length=100)
    logged_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-logged_at']

    def __str__(self):
        return f"Follow-up {self.follow_up_date} for {self.workload.bill_id}"