import re
from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Booking, Profile, Workout


def add_bootstrap_classes(form):
    for field in form.fields.values():
        css = 'form-select' if getattr(field.widget, 'input_type', '') == 'select' or field.widget.__class__.__name__ == 'Select' else 'form-control'
        field.widget.attrs.setdefault('class', css)


class RegisterForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_bootstrap_classes(self)

    username = forms.CharField(label='Логин', min_length=6)
    password = forms.CharField(label='Пароль', min_length=8, widget=forms.PasswordInput)
    name = forms.CharField(label='Имя')
    phone = forms.CharField(label='Телефон', help_text='8 (XXX) XXX-XX-XX')
    email = forms.EmailField(label='Email')

    def clean_username(self):
        username = self.cleaned_data['username']
        if not re.fullmatch(r'[A-Za-z0-9]{6,}', username):
            raise forms.ValidationError('Логин: минимум 6 символов, только латиница и цифры.')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('Такой логин уже занят.')
        return username

    def clean_name(self):
        name = self.cleaned_data['name']
        if not re.fullmatch(r'[А-Яа-яЁё\s-]+', name):
            raise forms.ValidationError('Имя должно быть на кириллице.')
        return name

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if not re.fullmatch(r'8 \(\d{3}\) \d{3}-\d{2}-\d{2}', phone):
            raise forms.ValidationError('Телефон должен быть в формате 8 (XXX) XXX-XX-XX.')
        return phone

    def save(self):
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            password=self.cleaned_data['password'],
            email=self.cleaned_data['email'],
        )
        Profile.objects.create(user=user, name=self.cleaned_data['name'], phone=self.cleaned_data['phone'])
        return user


class LoginForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_bootstrap_classes(self)

    username = forms.CharField(label='Логин')
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput)

    def clean(self):
        cleaned = super().clean()
        user = authenticate(username=cleaned.get('username'), password=cleaned.get('password'))
        if cleaned.get('username') and cleaned.get('password') and user is None:
            raise forms.ValidationError('Некорректный логин или пароль.')
        cleaned['user'] = user
        return cleaned


class BookingForm(forms.ModelForm):
    visit_at = forms.DateTimeField(
        label='Дата и время посещения',
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        input_formats=['%Y-%m-%dT%H:%M'],
    )

    class Meta:
        model = Booking
        fields = ['workout', 'visit_at', 'visit_type', 'comment']
        labels = {'workout': 'Вид тренировки', 'visit_type': 'Тип посещения', 'comment': 'Комментарий'}
        widgets = {'comment': forms.Textarea(attrs={'rows': 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_bootstrap_classes(self)
        self.fields['workout'].queryset = Workout.objects.filter(is_available=True)

    def clean_visit_at(self):
        visit_at = self.cleaned_data['visit_at']
        if visit_at <= timezone.now():
            raise forms.ValidationError('Нельзя записаться на прошедшую дату и время.')
        return visit_at


class BookingStatusForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['status']
        labels = {'status': 'Статус'}
