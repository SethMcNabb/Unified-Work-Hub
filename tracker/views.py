from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Sum, Count, Q
from .models import Workload, WorkingNote, FollowUpHistory
from django.utils import timezone


def queue_view(request):
    """
    Page 1: Main Spreadsheet Queue.
    Supports dynamic filtering (Assignee, Status, Search) and column sorting.
    """
    workloads = Workload.objects.all()

    # 1. Capture Filter Query Parameters
    selected_assignee = request.GET.get('assignee', '')
    selected_status = request.GET.get('status', '')
    search_query = request.GET.get('q', '')
    sort_by = request.GET.get('sort', '-outstanding_amount')

    if selected_assignee:
        workloads = workloads.filter(assignee=selected_assignee)
    if selected_status:
        workloads = workloads.filter(status=selected_status)
    if search_query:
        workloads = workloads.filter(
            Q(bill_id__icontains=search_query) |
            Q(utility_account_number__icontains=search_query) |
            Q(utility_provider__icontains=search_query) |
            Q(management_company__icontains=search_query)
        )

    # 2. Safe Column Sorting
    allowed_sorts = [
        'creation_date', '-creation_date',
        'original_amount', '-original_amount',
        'outstanding_amount', '-outstanding_amount',
        'last_action_date', '-last_action_date',
        'next_follow_up_date', '-next_follow_up_date',
        'assignee', '-assignee',
        'status', '-status',
    ]
    if sort_by in allowed_sorts:
        workloads = workloads.order_by(sort_by)

    # 3. Calculate Dynamic KPI Totals for Top Banner
    kpis = Workload.objects.aggregate(
        total_outstanding=Sum('outstanding_amount', filter=~Q(status='Resolved')),
        total_resolved=Sum('original_amount', filter=Q(status='Resolved')),
        open_count=Count('id', filter=~Q(status='Resolved')),
    )

    # Distinct list of assignees for the filter dropdown
    assignees = Workload.objects.values_list('assignee', flat=True).distinct().order_by('assignee')

    context = {
        'workloads': workloads,
        'assignees': assignees,
        'selected_assignee': selected_assignee,
        'selected_status': selected_status,
        'search_query': search_query,
        'current_sort': sort_by,
        'kpis': kpis,
    }
    return render(request, 'tracker/queue.html', context)

def workload_detail(request, pk):
    """
    Page 2: Individual Workload Workspace.
    Allows users to log new Working Notes, schedule new Follow-Up Dates, and update Status/Balance.
    """
    workload = get_object_or_404(Workload, pk=pk)

    if request.method == 'POST':
        action_type = request.POST.get('action_type')

        # Action A: Append a new Working Note (Counts as a real action -> updates last_action_date)
        if action_type == 'add_note':
            author = request.POST.get('author', workload.assignee).strip()
            note_text = request.POST.get('note_text', '').strip()
            if note_text:
                WorkingNote.objects.create(
                    workload=workload,
                    author=author or workload.assignee,
                    note_text=note_text
                )
                workload.last_action_date = timezone.now().date()
                workload.save()

        # Action B: Schedule a new Follow-Up Date (Scheduling only -> does NOT update last_action_date)
        elif action_type == 'add_followup':
            new_date = request.POST.get('follow_up_date')
            action_note = request.POST.get('action_note', '').strip()
            logged_by = request.POST.get('logged_by', workload.assignee).strip()
            if new_date:
                FollowUpHistory.objects.create(
                    workload=workload,
                    follow_up_date=new_date,
                    action_note=action_note,
                    logged_by=logged_by or workload.assignee
                )
                workload.next_follow_up_date = new_date
                workload.save()

        # Action C: Update Status or Outstanding Amount (Counts as a real action -> updates last_action_date)
        elif action_type == 'update_record':
            new_status = request.POST.get('status')
            new_outstanding = request.POST.get('outstanding_amount')
            if new_status:
                workload.status = new_status
            if new_outstanding is not None and new_outstanding != '':
                workload.outstanding_amount = new_outstanding
            workload.last_action_date = timezone.now().date()
            workload.save()

        return redirect('workload_detail', pk=workload.pk)

    # These lines MUST align with `if request.method == 'POST':` (4 spaces), NOT inside it
    context = {
        'workload': workload,
        'notes': workload.working_notes.all(),
        'followups': workload.follow_up_history.all(),
    }
    return render(request, 'tracker/detail.html', context)

def summary_view(request):
    """
    Page 3 (Stretch Challenge): Dynamic Executive & Team Workload Summary.
    Aggregates live SQL data by Assignee and Workload Type.
    """
    by_assignee = (
        Workload.objects.values('assignee')
        .annotate(
            total_records=Count('id'),
            active_records=Count('id', filter=~Q(status='Resolved')),
            active_dollars=Sum('outstanding_amount', filter=~Q(status='Resolved')),
            resolved_dollars=Sum('original_amount', filter=Q(status='Resolved')),
        )
        .order_by('-active_dollars')
    )

    by_type = (
        Workload.objects.values('workload_type')
        .annotate(
            count=Count('id'),
            total_original=Sum('original_amount'),
            total_outstanding=Sum('outstanding_amount', filter=~Q(status='Resolved')),
        )
        .order_by('-total_outstanding')
    )

    context = {
        'by_assignee': by_assignee,
        'by_type': by_type,
    }
    return render(request, 'tracker/summary.html', context)