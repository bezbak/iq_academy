from django.db import models
import secrets

class Certificate(models.Model):
    # Unique token for URL
    token = models.CharField(max_length=256, unique=True, db_index=True)
    
    # Personal info
    last_name = models.CharField(max_length=255)
    first_name = models.CharField(max_length=255)
    birth_date = models.CharField(max_length=32)  # DD.MM.YYYY
    birth_place = models.CharField(max_length=255, blank=True)
    participant_number = models.CharField(max_length=64, unique=True, db_index=True)
    
    # Exam info
    exam_name = models.CharField(max_length=255)  # telc Deutsch B2
    exam_level = models.CharField(max_length=255)  # Europaratsstufe B2
    exam_date = models.CharField(max_length=32)  # DD.MM.YYYY
    issue_date = models.CharField(max_length=32)  # DD.MM.YYYY
    exam_center = models.TextField()
    
    # Written exam scores
    reading_score = models.FloatField()
    reading_max = models.FloatField()
    grammar_score = models.FloatField()
    grammar_max = models.FloatField()
    listening_score = models.FloatField()
    listening_max = models.FloatField()
    writing_score = models.FloatField()
    writing_max = models.FloatField()
    written_total = models.FloatField()
    written_max = models.FloatField()
    
    # Oral exam scores
    presentation_score = models.FloatField()
    presentation_max = models.FloatField()
    discussion_score = models.FloatField()
    discussion_max = models.FloatField()
    problem_solving_score = models.FloatField()
    problem_solving_max = models.FloatField()
    oral_total = models.FloatField()
    oral_max = models.FloatField()
    
    # Total
    total_score = models.FloatField()
    total_max = models.FloatField()
    grade = models.CharField(max_length=128)  # Befriedigend, Gut, etc.
    
    # PDF
    pdf_file = models.FileField(upload_to='certificates/', blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.exam_name}"
    
    def save(self, *args, **kwargs):
        if not self.token:
            self.token = secrets.token_urlsafe(64)
        super().save(*args, **kwargs)
