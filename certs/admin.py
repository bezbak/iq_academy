from django.contrib import admin
from .models import Certificate

@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('participant_number', 'last_name', 'first_name', 'exam_name', 'grade', 'issue_date')
    list_filter = ('exam_name', 'grade', 'issue_date')
    search_fields = ('participant_number', 'last_name', 'first_name')
    readonly_fields = ('token', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Personal Information', {
            'fields': ('token', 'last_name', 'first_name', 'birth_date', 'birth_place', 'participant_number')
        }),
        ('Exam Information', {
            'fields': ('exam_name', 'exam_level', 'exam_date', 'issue_date', 'exam_center')
        }),
        ('Written Exam', {
            'fields': ('reading_score', 'reading_max', 'grammar_score', 'grammar_max', 'listening_score', 'listening_max', 'writing_score', 'writing_max', 'written_total', 'written_max')
        }),
        ('Oral Exam', {
            'fields': ('presentation_score', 'presentation_max', 'discussion_score', 'discussion_max', 'problem_solving_score', 'problem_solving_max', 'oral_total', 'oral_max')
        }),
        ('Results', {
            'fields': ('total_score', 'total_max', 'grade')
        }),
        ('PDF', {
            'fields': ('pdf_file',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
