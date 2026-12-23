from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('faculty/', views.faculty_list, name='faculty'),
    path('students/', views.student_list, name='students'),
    path('subjects/', views.subject_list, name='subjects'),
    path('classrooms/', views.classroom_list, name='classrooms'),
    path('syllabus-progress/', views.syllabus_progress, name='syllabus_progress'),
    path('exams/', views.exam_list, name='exams'),
    path('generate-ai-timetable/', views.generate_ai_timetable_view, name='generate_ai_timetable'),
    path('download-timetable-pdf/', views.download_timetable_pdf, name='download_timetable_pdf'),
    path('time-slots/', views.time_slot_list, name='time_slots'),
]
