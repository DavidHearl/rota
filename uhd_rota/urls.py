from django.urls import path
from . import views

urlpatterns = [
    path('timetable/', views.timetable, name='timetable'),
    path('middle-grade-rota/', views.middle_grade_rota, name='middle_grade_rota'),
    path('annual-leave/', views.annual_leave, name='annual_leave'),
]