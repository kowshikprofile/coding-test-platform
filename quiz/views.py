from django.shortcuts import render, get_object_or_404, redirect 
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .models import School, QuestionPaper, Question, TestAttempt, Submission
import subprocess, json
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Max

# -----------------------------
# Decorators
# -----------------------------
def admin_required(view_func):
    return user_passes_test(lambda u: u.groups.filter(name='Admin').exists())(view_func)

def student_required(view_func):
    return user_passes_test(lambda u: u.groups.filter(name='Student').exists())(view_func)

# -----------------------------
# Admin Upload / Manage Questions
# -----------------------------
@login_required
def admin_upload(request):
    papers = QuestionPaper.objects.all()
    attempts = TestAttempt.objects.all().order_by('-timestamp')

    if request.method == "POST":
        # ----------------- Add new question -----------------
        if "add_question" in request.POST:
            paper_id = request.POST.get("paper_id")
            paper = QuestionPaper.objects.get(id=paper_id)

            # Get the last order for this paper
            last_order = paper.questions.aggregate(Max('order'))['order__max'] or 0

            Question.objects.create(
                paper=paper,
                title=request.POST.get("title"),
                description=request.POST.get("description"),
                sample_input=request.POST.get("sample_input"),
                expected_output=request.POST.get("expected_output"),
                order=last_order + 1
            )
            return redirect(request.path)

        # ----------------- Update question -----------------
        if "update_question" in request.POST:
            q_id = request.POST.get("update_question")
            q = Question.objects.get(id=q_id)
            q.title = request.POST.get("title")
            q.description = request.POST.get("description")
            q.sample_input = request.POST.get("sample_input")
            q.expected_output = request.POST.get("expected_output")
            paper_id = request.POST.get("paper_id")
            q.paper = QuestionPaper.objects.get(id=paper_id)
            q.save()
            return redirect(request.path)

        # ----------------- Delete question -----------------
        if "delete_question" in request.POST:
            q_id = request.POST.get("delete_question")
            Question.objects.filter(id=q_id).delete()
            return redirect(request.path)

    return render(request, "quiz/admin_upload.html", {
        "papers": papers,
        "attempts": attempts
    })

# -----------------------------
# Clear all test results
# -----------------------------
@login_required
def clear_results(request):
    if request.method == "POST":
        TestAttempt.objects.all().delete()
        return redirect("quiz:admin_upload")
    return redirect("quiz:admin_upload")

# -----------------------------
# Render test page
# -----------------------------
@login_required
def test_view(request):
    schools = School.objects.all()
    return render(request, "quiz/test.html", {"schools": schools})

# -----------------------------
# Get questions for a selected school (AJAX)
# -----------------------------
@login_required
def get_questions_by_school(request, school_id):
    school = get_object_or_404(School, id=school_id)
    papers = QuestionPaper.objects.filter(school=school)
    questions_list = []

    for paper in papers:
        for q in paper.questions.all().order_by('order'):
            questions_list.append({
                "id": q.id,
                "title": q.title,
                "description": q.description,
                "sample_input": q.sample_input,
                "expected_output": q.expected_output
            })
    return JsonResponse({"questions": questions_list})

# -----------------------------
# Run code endpoint
# -----------------------------
@csrf_exempt
@login_required
@csrf_exempt
@login_required
def run_code(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid method"}, status=400)

    try:
        data = json.loads(request.body)
        code = data.get("code", "")
        lang = data.get("language", "python")
        question_id = data.get("question_id")

        output = ""
        passed = False

        # Fetch expected output from database
        question = Question.objects.get(id=question_id)
        expected_output = question.expected_output.strip()

        # --------------------- Python ---------------------
        if lang == "python":
            try:
                result = subprocess.run(
                    ["python", "-c", code],
                    capture_output=True, text=True, timeout=5
                )
                output = (result.stdout + result.stderr).strip()
                passed = (output == expected_output)
            except Exception as e:
                output = str(e)
                passed = False

        # --------------------- Java ---------------------
        elif lang == "java":
            import tempfile, os
            try:
                with tempfile.TemporaryDirectory() as tmpdir:
                    file_path = os.path.join(tmpdir, "Main.java")
                    with open(file_path, "w") as f:
                        f.write(code)
                    
                    # Compile Java
                    compile_proc = subprocess.run(
                        ["javac", file_path],
                        capture_output=True, text=True
                    )
                    if compile_proc.returncode != 0:
                        output = compile_proc.stderr.strip()
                        passed = False
                    else:
                        # Run Java
                        run_proc = subprocess.run(
                            ["java", "-cp", tmpdir, "Main"],
                            capture_output=True, text=True, timeout=5
                        )
                        output = (run_proc.stdout + run_proc.stderr).strip()
                        passed = (output == expected_output)
            except Exception as e:
                output = str(e)
                passed = False

        # --------------------- C ---------------------
        elif lang == "c":
            import tempfile, os
            try:
                with tempfile.TemporaryDirectory() as tmpdir:
                    file_path = os.path.join(tmpdir, "prog.c")
                    exe_path = os.path.join(tmpdir, "prog.out")
                    with open(file_path, "w") as f:
                        f.write(code)

                    # Compile C
                    compile_proc = subprocess.run(
                        ["gcc", file_path, "-o", exe_path],
                        capture_output=True, text=True
                    )
                    if compile_proc.returncode != 0:
                        output = compile_proc.stderr.strip()
                        passed = False
                    else:
                        # Run executable
                        run_proc = subprocess.run(
                            [exe_path],
                            capture_output=True, text=True, timeout=5
                        )
                        output = (run_proc.stdout + run_proc.stderr).strip()
                        passed = (output == expected_output)
            except Exception as e:
                output = str(e)
                passed = False

        return JsonResponse({"passed": passed, "output": output})

    except Exception as e:
        return JsonResponse({"passed": False, "output": str(e)}, status=500)

# -----------------------------
# Submit test endpoint
# -----------------------------
@csrf_exempt
@login_required
def start_test(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid method"}, status=400)

    try:
        data = json.loads(request.body)
        submissions_data = data.get("submissions", [])

        # Get student's school
        school = getattr(request.user, "studentprofile", None)
        if school:
            school = school.school
        else:
            school = None

        # Get first question paper for this school
        paper = QuestionPaper.objects.filter(school=school).first() if school else None

        attempt = TestAttempt.objects.create(
            student=request.user,
            school=school,
            paper=paper
        )

        for sub in submissions_data:
            question = Question.objects.get(id=sub["question_id"])
            Submission.objects.create(
                attempt=attempt,
                question=question,
                language=sub["language"],
                code=sub["code"],
                passed=(sub["status"] == "passed")
            )

        return JsonResponse({"attempt_id": attempt.id})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

# -----------------------------
# View test result page
# -----------------------------
@login_required
def result_view(request, attempt_id):
    attempt = get_object_or_404(TestAttempt, id=attempt_id)

    # Allow admin to see all results, student only their own
    if request.user.groups.filter(name="Student").exists() and attempt.student != request.user:
        return redirect("quiz:test")

    submissions = Submission.objects.filter(attempt=attempt)

    # Score = number of passed submissions
    score = submissions.filter(passed=True).count()

    # Total = number of questions in that school’s paper(s)
    total_questions = Question.objects.filter(
        paper__school=attempt.school
    ).distinct().count()

    # Save score
    attempt.score = score
    attempt.save(update_fields=["score"])

    return render(request, "quiz/result.html", {
        "attempt": attempt,
        "subs": submissions,
        "score": score,
        "total": total_questions
    })
