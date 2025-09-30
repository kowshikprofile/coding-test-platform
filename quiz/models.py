from django.db import models
from django.contrib.auth.models import User

# Supported languages
LANG_CHOICES = [
    ('python', 'Python'),
    ('java', 'Java'),
    ('c', 'C'),
]

# ------------------------------
# SCHOOL
# ------------------------------
class School(models.Model):
    name = models.CharField(max_length=255, unique=True)
    address = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

# ------------------------------
# STUDENT PROFILE
# ------------------------------
class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    school = models.ForeignKey(School, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.user.username} - {self.school.name}"

# ------------------------------
# QUESTION PAPER
# ------------------------------
class QuestionPaper(models.Model):
    title = models.CharField(max_length=255)
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='papers', default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.school.name})"

# ------------------------------
# QUESTIONS
# ------------------------------
class Question(models.Model):
    paper = models.ForeignKey(QuestionPaper, on_delete=models.CASCADE, related_name='questions')
    title = models.CharField(max_length=200)
    description = models.TextField()
    sample_input = models.TextField(blank=True, null=True)
    expected_output = models.TextField(blank=True, null=True)
    order = models.PositiveIntegerField(default=1) 
    
    class Meta:
        ordering = ['order'] 

    def __str__(self):
        return f"{self.title} ({self.paper.title})"

# ------------------------------
# TEST ATTEMPT
# ------------------------------
class TestAttempt(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    school = models.ForeignKey(School, on_delete=models.CASCADE)
    paper = models.ForeignKey(QuestionPaper, on_delete=models.CASCADE)
    score = models.IntegerField(default=0)
    timestamp = models.DateTimeField(auto_now_add=True)

# ------------------------------
# SUBMISSION
# ------------------------------
class Submission(models.Model):
    attempt = models.ForeignKey(TestAttempt, on_delete=models.CASCADE, related_name='subs')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    language = models.CharField(max_length=20, choices=LANG_CHOICES)
    code = models.TextField()
    output = models.TextField(blank=True)
    passed = models.BooleanField(default=False)
