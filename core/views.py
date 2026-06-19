from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from .forms import BookingForm, BookingStatusForm, LoginForm, RegisterForm
from .models import Booking, Workout


def home(request):
    return render(request, 'core/home.html')


def register_view(request):
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Регистрация прошла успешно.')
        return redirect('workouts')
    return render(request, 'core/register.html', {'form': form})


def login_view(request):
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.cleaned_data['user'])
        if form.cleaned_data['user'].username == 'Admin':
            return redirect('admin_panel')
        return redirect('workouts')
    return render(request, 'core/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def workouts_view(request):
    workouts = Workout.objects.all()
    return render(request, 'core/workouts.html', {'workouts': workouts})


@login_required
def booking_view(request):
    form = BookingForm(request.POST or None)
    workout_id = request.GET.get('workout')
    if workout_id and request.method == 'GET':
        form.initial['workout'] = workout_id
    if request.method == 'POST' and form.is_valid():
        booking = form.save(commit=False)
        booking.client = request.user
        booking.status = Booking.Status.NEW
        booking.save()
        messages.success(request, 'Запись создана со статусом «Новая».')
        return redirect('account')
    return render(request, 'core/booking.html', {'form': form})


@login_required
def account_view(request):
    bookings = Booking.objects.filter(client=request.user).select_related('workout')
    return render(request, 'core/account.html', {'bookings': bookings})


@login_required
def admin_panel_view(request):
    if request.user.username != 'Admin':
        messages.error(request, 'Доступ только для администратора.')
        return redirect('workouts')
    if request.method == 'POST':
        booking = get_object_or_404(Booking, pk=request.POST.get('booking_id'))
        form = BookingStatusForm(request.POST, instance=booking)
        if form.is_valid():
            form.save()
            messages.success(request, 'Статус записи обновлен.')
        return redirect('admin_panel')
    bookings = Booking.objects.select_related('client', 'client__profile', 'workout')
    status_form = BookingStatusForm()
    return render(request, 'core/admin_panel.html', {'bookings': bookings, 'status_form': status_form})
