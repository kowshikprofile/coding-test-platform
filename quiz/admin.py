from django.contrib import admin
from .models import School, StudentProfile, QuestionPaper, Question, TestAttempt, Submission

admin.site.register(School)
admin.site.register(StudentProfile)
admin.site.register(QuestionPaper)
admin.site.register(Question)
admin.site.register(TestAttempt)
admin.site.register(Submission)