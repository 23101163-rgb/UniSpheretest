from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Complaint
from .forms import ComplaintForm, ComplaintResponseForm

@login_required
def complaint_submit(request):
    if request.method == 'POST':
        form = ComplaintForm(request.POST)
        if form.is_valid():
            c = form.save(commit=False)
            c.submitted_by = request.user
            c.save()
            messages.success(request, 'Complaint submitted successfully.')
            return redirect('complaints:my_complaints')
    else:
        form = ComplaintForm()
    return render(request, 'complaints/complaint_form.html', {'form': form})

@login_required
def my_complaints(request):
    complaints = Complaint.objects.filter(submitted_by=request.user)
    return render(request, 'complaints/my_complaints.html', {'complaints': complaints})

@login_required
def complaint_detail(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk)
    if complaint.submitted_by != request.user and not request.user.is_admin_user():
        messages.error(request, 'Access denied.')
        return redirect('complaints:my_complaints')
    return render(request, 'complaints/complaint_detail.html', {'complaint': complaint})

@login_required
def complaint_manage(request):
    if not request.user.is_admin_user():
        messages.error(request, 'Access denied.')
        return redirect('accounts:dashboard')
    complaints = Complaint.objects.all()
    status_filter = request.GET.get('status', '')
    if status_filter:
        complaints = complaints.filter(status=status_filter)
    return render(request, 'complaints/complaint_manage.html', {'complaints': complaints})

@login_required
def complaint_respond(request, pk):
    if not request.user.is_admin_user():
        messages.error(request, 'Access denied.')
        return redirect('accounts:dashboard')
    complaint = get_object_or_404(Complaint, pk=pk)
    if request.method == 'POST':
        form = ComplaintResponseForm(request.POST, instance=complaint)
        if form.is_valid():
            form.save()
            messages.success(request, 'Response updated.')
            return redirect('complaints:manage')
    else:
        form = ComplaintResponseForm(instance=complaint)
    return render(request, 'complaints/complaint_respond.html', {'form': form, 'complaint': complaint})
