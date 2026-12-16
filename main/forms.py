from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import Course


class MyUserCreationForm(UserCreationForm):

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            raise ValidationError('Пароли не совпадают!')

        return password2


class RegisterForm(MyUserCreationForm):

    class Meta:
        model = User
        fields = ['username', 'password1', 'password2']


class AddStudentForm(MyUserCreationForm):

    course = forms.ModelChoiceField(
        queryset=Course.objects.all(),
        label='Выберите курс'
    )

    class Meta:
        model = User
        fields = ['username', 'password1', 'password2']