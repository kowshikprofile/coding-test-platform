from django.urls import path
from . import views

app_name = 'quiz'

urlpatterns = [
    path('admin_upload/', views.admin_upload, name='admin_upload'),  # Admin panel
    path('test/', views.test_view, name='test'),                     # Test page
    path('start_test/', views.start_test, name='start_test'),        # Submit test
    path('submit_test/', views.start_test, name='submit_test'),
    path('result/<int:attempt_id>/', views.result_view, name='result'),  # View result
    path('clear_results/', views.clear_results, name='clear_results'),   # Clear all results
    path('run_code/', views.run_code, name='run_code'),              # Run code endpoint
    path('get_questions_by_school/<int:school_id>/', views.get_questions_by_school, name='get_questions_by_school'),

]




