from django.shortcuts import render, redirect
from datetime import datetime, timedelta
import calendar
from .models import Clinic, TimetableEntry, Staff, StaffAssignment, AnnualLeave

def timetable(request):
    if request.method == 'POST':
        # Handle saving assignments
        today = datetime.now()
        week_start = today - timedelta(days=today.weekday())
        for i in range(5):
            date = week_start + timedelta(days=i)
            day_name = date.strftime('%A').lower()
            for shift in ['am', 'pm']:
                clinic_ids = [id for id in request.POST.getlist(f'{day_name}_{shift}') if id]
                if clinic_ids:
                    entry, created = TimetableEntry.objects.get_or_create(
                        date=date,
                        shift=shift.upper()
                    )
                    entry.clinics.set(clinic_ids)
                else:
                    # Remove if empty
                    TimetableEntry.objects.filter(date=date, shift=shift.upper()).delete()
        return redirect('timetable')
    
    edit_mode = request.GET.get('edit', 'false') == 'true'
    today = datetime.now()
    week_start = today - timedelta(days=today.weekday())
    days = []
    
    # Define colors for clinics
    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c', '#34495e', '#e67e22', '#16a085', '#27ae60', '#2980b9', '#8e44ad', '#d35400', '#c0392b', '#7f8c8d']
    clinics = Clinic.objects.all()
    clinic_colors = {}
    for i, clinic in enumerate(clinics):
        clinic_colors[clinic.id] = colors[i % len(colors)]
    
    clinics_with_colors = [{'id': c.id, 'name': c.name, 'color': clinic_colors[c.id]} for c in clinics]
    
    for i in range(5):
        date = week_start + timedelta(days=i)
        day_name = date.strftime('%A')
        am_entry = TimetableEntry.objects.filter(date=date, shift='AM').first()
        pm_entry = TimetableEntry.objects.filter(date=date, shift='PM').first()
        am_clinics = list(am_entry.clinics.all()) if am_entry else []
        pm_clinics = list(pm_entry.clinics.all()) if pm_entry else []
        days.append({
            'name': day_name,
            'lower_name': day_name.lower(),
            'date': date,
            'am_clinics': [{'name': c.name, 'color': clinic_colors[c.id], 'id': c.id} for c in am_clinics],
            'pm_clinics': [{'name': c.name, 'color': clinic_colors[c.id], 'id': c.id} for c in pm_clinics],
            'am_clinic_ids': [c.id for c in am_clinics],
            'pm_clinic_ids': [c.id for c in pm_clinics],
        })
    context = {
        'days': days,
        'edit_mode': edit_mode,
        'clinics': clinics_with_colors,
    }
    return render(request, 'uhd_rota/timetable.html', context)

def middle_grade_rota(request):
    week_offset = int(request.GET.get('week_offset', 0))
    selected_person = request.GET.get('person', 'all')
    edit_mode = request.GET.get('edit', 'false') == 'true'
    today = datetime.now()
    week_start = today - timedelta(days=today.weekday()) + timedelta(weeks=week_offset)
    
    # Define colors for clinics
    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c', '#34495e', '#e67e22', '#16a085', '#27ae60', '#2980b9', '#8e44ad', '#d35400', '#c0392b', '#7f8c8d']
    clinics = Clinic.objects.all()
    clinic_colors = {}
    for i, clinic in enumerate(clinics):
        clinic_colors[clinic.id] = colors[i % len(colors)]
    
    if request.method == 'POST' and edit_mode:
        for i in range(5):
            date = week_start + timedelta(days=i)
            day_name = date.strftime('%A').lower()
            for shift in ['am', 'pm']:
                staff_id = request.POST.get(f'{day_name}_{shift}_staff')
                clinic_id = request.POST.get(f'{day_name}_{shift}_clinic')
                if staff_id and clinic_id:
                    staff = Staff.objects.get(id=staff_id)
                    clinic = Clinic.objects.get(id=clinic_id)
                    StaffAssignment.objects.update_or_create(
                        date=date,
                        shift=shift.upper(),
                        staff=staff,
                        defaults={'clinic': clinic}
                    )
        return redirect(f'{request.path}?week_offset={week_offset}&person={selected_person}&edit=true')
    
    days = []
    for i in range(5):
        date = week_start + timedelta(days=i)
        day_name = date.strftime('%A')
        am_assignments = StaffAssignment.objects.filter(date=date, shift='AM')
        pm_assignments = StaffAssignment.objects.filter(date=date, shift='PM')
        if selected_person == 'all':
            am_day_assignments = [{'staff': a.staff, 'clinic': a.clinic, 'clinic_color': clinic_colors[a.clinic.id]} for a in am_assignments]
            pm_day_assignments = [{'staff': a.staff, 'clinic': a.clinic, 'clinic_color': clinic_colors[a.clinic.id]} for a in pm_assignments]
        else:
            staff = Staff.objects.get(name=selected_person)
            am_assignment = am_assignments.filter(staff=staff).first()
            pm_assignment = pm_assignments.filter(staff=staff).first()
            am_day_assignments = [{'staff': staff, 'clinic': am_assignment.clinic, 'clinic_color': clinic_colors[am_assignment.clinic.id]} for a in [am_assignment] if am_assignment]
            pm_day_assignments = [{'staff': staff, 'clinic': pm_assignment.clinic, 'clinic_color': clinic_colors[pm_assignment.clinic.id]} for a in [pm_assignment] if pm_assignment]
        days.append({
            'name': day_name,
            'lower_name': day_name.lower(),
            'date': date,
            'am_assignments': am_day_assignments,
            'pm_assignments': pm_day_assignments,
        })
    
    prev_week = week_offset - 1
    next_week = week_offset + 1
    
    people = list(Staff.objects.values_list('name', flat=True))
    all_staff = Staff.objects.all()
    clinics = Clinic.objects.all()
    
    context = {
        'week_start': week_start,
        'days': days,
        'prev_week': prev_week,
        'next_week': next_week,
        'selected_person': selected_person,
        'people': people,
        'week_offset': week_offset,
        'edit_mode': edit_mode,
        'all_staff': all_staff,
        'clinics': clinics,
    }
    return render(request, 'uhd_rota/middle_grade_rota.html', context)

def annual_leave(request):
    if request.method == 'POST':
        staff_name = request.POST.get('staff_name')
        dates_str = request.POST.get('dates')
        reason = request.POST.get('reason')
        if staff_name and dates_str:
            staff, created = Staff.objects.get_or_create(name=staff_name)
            dates = dates_str.split(',')
            for date_str in dates:
                if date_str:  # skip empty
                    date = datetime.strptime(date_str, '%Y-%m-%d').date()
                    AnnualLeave.objects.update_or_create(
                        staff=staff,
                        date=date,
                        defaults={'reason': reason}
                    )
        return redirect('annual_leave')
    
    year = int(request.GET.get('year', datetime.now().year))
    month = int(request.GET.get('month', datetime.now().month))
    cal = calendar.monthcalendar(year, month)
    month_name = calendar.month_name[month]
    prev_month = month - 1 if month > 1 else 12
    prev_year = year if month > 1 else year - 1
    next_month = month + 1 if month < 12 else 1
    next_year = year if month < 12 else year + 1
    
    # Create calendar with leaves
    calendar_with_leaves = []
    for week in cal:
        week_with_leaves = []
        for day in week:
            if day != 0:
                date_str = f"{year:04d}-{month:02d}-{day:02d}"
                names = [f"{leave.staff.name} ({leave.reason})" for leave in AnnualLeave.objects.filter(date__year=year, date__month=month, date__day=day)]
                week_with_leaves.append({'day': day, 'date_str': date_str, 'names': names})
            else:
                week_with_leaves.append({'day': 0, 'date_str': '', 'names': []})
        calendar_with_leaves.append(week_with_leaves)
    
    context = {
        'calendar': calendar_with_leaves,
        'month_name': month_name,
        'year': year,
        'prev_year': prev_year,
        'prev_month': prev_month,
        'next_year': next_year,
        'next_month': next_month,
    }
    return render(request, 'uhd_rota/annual_leave.html', context)
