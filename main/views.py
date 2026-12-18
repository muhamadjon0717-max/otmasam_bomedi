
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.views.decorators.http import require_POST

from .models import Course, Student, Enrollment
from .forms import RegisterForm, AddStudentForm


# Главная страница
def start(request):
    if request.user.is_authenticated:
        return redirect('home')
    return redirect('register')


# Вход
def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = AuthenticationForm(request, data=request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, 'Ты успешно вошёл!')
            return redirect('home')

    return render(request, 'login.html', {'form': form})


# Регистрация
def register(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = RegisterForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            user = form.save()
            Student.objects.create(user=user)
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('home')

    return render(request, 'register.html', {'form': form})


# Выход
@login_required
@require_POST
def user_logout(request):
    logout(request)
    return redirect('login')


# Главная страница после входа
@login_required(login_url='login')
def home(request):
    courses = Course.objects.all()
    students = Student.objects.select_related('user').all()

    return render(request, 'home.html', {
        'courses': courses,
        'students': students
    })


# Информация о курсе
@login_required(login_url='login')
def course_detail(request, id):
    course = get_object_or_404(Course, id=id)

    enrollments = Enrollment.objects.filter(
        course=course
    ).select_related('student__user')

    return render(request, 'course.html', {
        'course': course,
        'enrollments': enrollments
    })


# Запись на курс
@login_required(login_url='login')
@require_POST
def enroll_course(request, id):
    course = get_object_or_404(Course, id=id)

    if request.user.is_staff:
        return redirect('course_detail', id=id)

    student, created = Student.objects.get_or_create(
        user=request.user
    )

    enrollment, created = Enrollment.objects.get_or_create(
        student=student,
        course=course
    )

    if created:
        messages.success(request, 'Ты записался на курс!')
    else:
        messages.info(request, 'Ты уже записан на этот курс.')

    return redirect('home')


# Добавить курс — только администратор
@staff_member_required
def add_course(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')

        if name and description:
            Course.objects.create(
                name=name,
                description=description
            )

            messages.success(request, 'Курс добавлен!')
            return redirect('home')

    return render(request, 'add_course.html')


# Изменить курс — только администратор
@staff_member_required
def edit_course(request, id):
    course = get_object_or_404(Course, id=id)

    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')

        if name and description:
            course.name = name
            course.description = description
            course.save()

            messages.success(request, 'Курс изменён!')
            return redirect('home')

    return render(request, 'edit_course.html', {
        'course': course
    })


# Удалить курс — только администратор
@staff_member_required
@require_POST
def delete_course(request, id):
    course = get_object_or_404(Course, id=id)
    course.delete()

    messages.success(request, 'Курс удалён!')
    return redirect('home')


# Добавить студента — только администратор
@staff_member_required
def add_student(request):
    form = AddStudentForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            user = form.save()

            student = Student.objects.create(user=user)
            course = form.cleaned_data['course']

            Enrollment.objects.create(
                student=student,
                course=course
            )

            messages.success(request, 'Студент добавлен!')
            return redirect('home')

    return render(request, 'add_student.html', {
        'form': form
    })


# Изменить студента — только администратор
@staff_member_required
def edit_student(request, id):
    student = get_object_or_404(Student, id=id)

    if request.method == 'POST':
        username = request.POST.get('username')

        if username:
            student.user.username = username
            student.user.save()

            messages.success(request, 'Студент изменён!')
            return redirect('home')

    return render(request, 'edit_student.html', {
        'student': student
    })


# Удалить студента — только администратор
@staff_member_required
@require_POST
def delete_student(request, id):
    student = get_object_or_404(Student, id=id)
    student.user.delete()

    messages.success(request, 'Студент удалён!')
    return redirect('home')
