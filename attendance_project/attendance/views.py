from django.contrib.auth import logout
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Q, Count
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Student, Subject, Attendance
from .forms import StudentForm, SubjectForm, AttendanceForm, AttendanceFilterForm


def dashboard(request):
    total_students = Student.objects.filter(is_active=True).count()
    total_subjects = Subject.objects.count()
    total_attendance_records = Attendance.objects.count()

    # Recent attendance records
    recent_attendance = Attendance.objects.select_related('student', 'subject').order_by('-created_at')[:5]

    # Attendance statistics
    attendance_stats = Attendance.objects.values('status').annotate(count=Count('status'))

    context = {
        'total_students': total_students,
        'total_subjects': total_subjects,
        'total_attendance_records': total_attendance_records,
        'recent_attendance': recent_attendance,
        'attendance_stats': attendance_stats,
    }

    return render(request, 'attendance/dashboard.html', context)


# Student Views
def student_list(request):
    students = Student.objects.all()
    search_query = request.GET.get('search')

    if search_query:
        students = students.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(student_id__icontains=search_query) |
            Q(email__icontains=search_query)
        )

    paginator = Paginator(students, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'attendance/student_list.html', {'page_obj': page_obj, 'search_query': search_query})


def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student created successfully!')
            return redirect('student_list')
    else:
        form = StudentForm()

    return render(request, 'attendance/student_form.html', {'form': form, 'title': 'Add Student'})


def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student updated successfully!')
            return redirect('student_list')
    else:
        form = StudentForm(instance=student)

    return render(request, 'attendance/student_form.html', {'form': form, 'title': 'Edit Student'})


def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.delete()
        messages.success(request, 'Student deleted successfully!')
        return redirect('student_list')

    return render(request, 'attendance/confirm_delete.html', {'object': student, 'type': 'Student'})


# Subject Views
def subject_list(request):
    subjects = Subject.objects.all()
    return render(request, 'attendance/subject_list.html', {'subjects': subjects})


def subject_create(request):
    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Subject created successfully!')
            return redirect('subject_list')
    else:
        form = SubjectForm()

    return render(request, 'attendance/subject_form.html', {'form': form, 'title': 'Add Subject'})


def subject_update(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=subject)
        if form.is_valid():
            form.save()
            messages.success(request, 'Subject updated successfully!')
            return redirect('subject_list')
    else:
        form = SubjectForm(instance=subject)

    return render(request, 'attendance/subject_form.html', {'form': form, 'title': 'Edit Subject'})


def subject_delete(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        subject.delete()
        messages.success(request, 'Subject deleted successfully!')
        return redirect('subject_list')

    return render(request, 'attendance/confirm_delete.html', {'object': subject, 'type': 'Subject'})


# Attendance Views
def attendance_list(request):
    attendance_records = Attendance.objects.select_related('student', 'subject', 'recorded_by').all()
    filter_form = AttendanceFilterForm(request.GET)

    if filter_form.is_valid():
        if filter_form.cleaned_data['student']:
            attendance_records = attendance_records.filter(student=filter_form.cleaned_data['student'])
        if filter_form.cleaned_data['subject']:
            attendance_records = attendance_records.filter(subject=filter_form.cleaned_data['subject'])
        if filter_form.cleaned_data['date_from']:
            attendance_records = attendance_records.filter(date__gte=filter_form.cleaned_data['date_from'])
        if filter_form.cleaned_data['date_to']:
            attendance_records = attendance_records.filter(date__lte=filter_form.cleaned_data['date_to'])
        if filter_form.cleaned_data['status']:
            attendance_records = attendance_records.filter(status=filter_form.cleaned_data['status'])

    paginator = Paginator(attendance_records, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'attendance/attendance_list.html', {
        'page_obj': page_obj,
        'filter_form': filter_form
    })


@login_required
def attendance_create(request):
    if request.method == 'POST':
        form = AttendanceForm(request.POST)
        if form.is_valid():
            attendance = form.save(commit=False)
            attendance.recorded_by = request.user
            attendance.save()
            messages.success(request, 'Attendance recorded successfully!')
            return redirect('attendance_list')
    else:
        form = AttendanceForm()

    return render(request, 'attendance/attendance_form.html', {'form': form, 'title': 'Record Attendance'})


@login_required
def attendance_update(request, pk):
    attendance = get_object_or_404(Attendance, pk=pk)
    if request.method == 'POST':
        form = AttendanceForm(request.POST, instance=attendance)
        if form.is_valid():
            form.save()
            messages.success(request, 'Attendance updated successfully!')
            return redirect('attendance_list')
    else:
        form = AttendanceForm(instance=attendance)

    return render(request, 'attendance/attendance_form.html', {'form': form, 'title': 'Edit Attendance'})


def attendance_delete(request, pk):
    attendance = get_object_or_404(Attendance, pk=pk)
    if request.method == 'POST':
        attendance.delete()
        messages.success(request, 'Attendance record deleted successfully!')
        return redirect('attendance_list')

    return render(request, 'attendance/confirm_delete.html', {'object': attendance, 'type': 'Attendance Record'})


# API Views for AJAX
def get_student_attendance(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    attendance_records = Attendance.objects.filter(student=student).values(
        'date', 'subject__name', 'status'
    )

    return JsonResponse(list(attendance_records), safe=False)


def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully!')
    return redirect('dashboard')
