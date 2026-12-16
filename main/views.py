
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.views.decorators.http import require_POST

from .models import Course, Student, Enrollment
from .forms import RegisterForm, AddStudentForm


# ВХОД
def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            login(request, form.get_user())
            return redirect('home')
    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {'form': form})


# РЕГИСТРАЦИЯ
def register(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            Student.objects.create(user=user)
            login(request, user)
            messages.success(request, 'Регистрация успешна!')
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'register.html', {'form': form})


# ВЫХОД
@login_required(login_url='login')
@require_POST
def user_logout(request):
    logout(request)
    return redirect('login')


# ГЛАВНАЯ
def home(request):
    if not request.user.is_authenticated:
        return redirect('register')

    courses = Course.objects.all()
    return render(request, 'home.html', {'courses': courses})


# СТРАНИЦА КУРСА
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


# ЗАПИСЬ НА КУРС
@login_required(login_url='login')
@require_POST
def enroll_course(request, id):
    if request.user.is_staff:
        return redirect('course_detail', id=id)

    course = get_object_or_404(Course, id=id)
    student = get_object_or_404(Student, user=request.user)

    Enrollment.objects.get_or_create(
        student=student,
        course=course
    )

    messages.success(request, 'Вы записались на курс!')
    return redirect('home')


# ДОБАВИТЬ КУРС
@staff_member_required(login_url='login')
def add_course(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()

        if name and description:
            Course.objects.create(
                name=name,
                description=description
            )
            messages.success(request, 'Курс добавлен!')
            return redirect('home')

        messages.error(request, 'Заполни все поля!')

    return render(request, 'add_course.html')


# ИЗМЕНИТЬ КУРС
@staff_member_required(login_url='login')
def edit_course(request, id):
    course = get_object_or_404(Course, id=id)

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()

        if name and description:
            course.name = name
            course.description = description
            course.save()
            messages.success(request, 'Курс изменён!')
            return redirect('home')

        messages.error(request, 'Заполни все поля!')

    return render(request, 'edit_course.html', {'course': course})


# УДАЛИТЬ КУРС
@staff_member_required(login_url='login')
@require_POST
def delete_course(request, id):
    course = get_object_or_404(Course, id=id)
    course.delete()
    messages.success(request, 'Курс удалён!')
    return redirect('home')


# ДОБАВИТЬ УЧЕНИКА
@staff_member_required(login_url='login')
def add_student(request):
    if request.method == 'POST':
        form = AddStudentForm(request.POST)

        if form.is_valid():
            course = form.cleaned_data['course']
            user = form.save()
            student = Student.objects.create(user=user)

            Enrollment.objects.create(
                student=student,
                course=course
            )

            messages.success(request, 'Ученик добавлен!')
            return redirect('home')
    else:
        form = AddStudentForm()

    return render(request, 'add_student.html', {'form': form})


# ИЗМЕНИТЬ УЧЕНИКА
@staff_member_required(login_url='login')
def edit_student(request, id):
    student = get_object_or_404(Student, id=id)

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()

        if username:
            student.user.username = username
            student.user.save()
            messages.success(request, 'Ученик изменён!')
            return redirect('home')

        messages.error(request, 'Введи имя ученика!')

    return render(request, 'edit_student.html', {
        'student': student
    })


# УДАЛИТЬ УЧЕНИКА
@staff_member_required(login_url='login')
@require_POST
def delete_student(request, id):
    student = get_object_or_404(Student, id=id)
    student.user.delete()
    messages.success(request, 'Ученик удалён!')
    return redirect('home')
