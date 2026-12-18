
from django.urls import path
from . import views

urlpatterns = [
    path('', views.start, name='start'),
    path('home/', views.home, name='home'),

    # Вход и регистрация
    path('login/', views.user_login, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.user_logout, name='logout'),

    # Курсы
    path('course/<int:id>/', views.course_detail, name='course_detail'),
    path('enroll/<int:id>/', views.enroll_course, name='enroll_course'),

    # Управление курсами
    path('add-course/', views.add_course, name='add_course'),
    path('edit-course/<int:id>/', views.edit_course, name='edit_course'),
    path('delete-course/<int:id>/', views.delete_course, name='delete_course'),

    # Управление студентами
    path('add-student/', views.add_student, name='add_student'),
    path('edit-student/<int:id>/', views.edit_student, name='edit_student'),
    path('delete-student/<int:id>/', views.delete_student, name='delete_student'),
]
