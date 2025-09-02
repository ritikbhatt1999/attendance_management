from django.contrib import admin
from .models import Student, Subject, Attendance

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'first_name', 'last_name', 'email', 'is_active']
    list_filter = ['is_active', 'gender', 'enrollment_date']
    search_fields = ['student_id', 'first_name', 'last_name', 'email']
    ordering = ['student_id']

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'credits']
    search_fields = ['code', 'name']

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['student', 'subject', 'date', 'status', 'recorded_by']
    list_filter = ['status', 'date', 'subject']
    search_fields = ['student__first_name', 'student__last_name', 'subject__name']
    date_hierarchy = 'date'
