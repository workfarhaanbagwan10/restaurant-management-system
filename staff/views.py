from django.shortcuts import render
from .models import StaffProfile, StaffSchedule, StaffPerformance

def staff_list(request):
    staff = StaffProfile.objects.all()
    return render(request, 'staff/staff_list.html', {'staff': staff})

def create_staff(request):
    return render(request, 'staff/create_staff.html')

def staff_detail(request, pk):
    staff_member = StaffProfile.objects.get(pk=pk)
    return render(request, 'staff/staff_detail.html', {'staff_member': staff_member})

def schedule_view(request):
    schedules = StaffSchedule.objects.all()
    return render(request, 'staff/schedule.html', {'schedules': schedules})

def performance_view(request):
    performances = StaffPerformance.objects.all()
    return render(request, 'staff/performance.html', {'performances': performances})
