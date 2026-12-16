from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Workload, WorkingNote, FollowUpHistory

@admin.register(Workload)
class WorkloadAdmin(admin.ModelAdmin):
    list_display = ('bill_id', 'utility_account_number', 'utility_provider', 'assignee', 'status', 'outstanding_amount', 'next_follow_up_date')
    list_filter = ('status', 'assignee', 'workload_type')
    search_fields = ('bill_id', 'utility_account_number', 'utility_provider')

@admin.register(WorkingNote)
class WorkingNoteAdmin(admin.ModelAdmin):
    list_display = ('workload', 'author', 'created_at', 'note_text')

@admin.register(FollowUpHistory)
class FollowUpHistoryAdmin(admin.ModelAdmin):
    list_display = ('workload', 'follow_up_date', 'logged_by', 'logged_at', 'action_note')