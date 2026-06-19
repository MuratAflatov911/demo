from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from core.models import Profile, Workout


class Command(BaseCommand):
    help = 'Создает администратора и демо-тренировки FitTime'

    def handle(self, *args, **options):
        admin, created = User.objects.get_or_create(username='Admin', defaults={'email': 'admin@fittime.local', 'is_staff': True, 'is_superuser': True})
        admin.set_password('FitTimeAdmin')
        admin.is_staff = True
        admin.is_superuser = True
        admin.save()
        Profile.objects.get_or_create(user=admin, defaults={'name': 'Администратор', 'phone': '8 (999) 000-00-00'})
        workouts = [
            ('Силовая тренировка', 'Упражнения для развития силы и выносливости.', 1200, '60 минут'),
            ('Йога', 'Спокойная практика для гибкости и восстановления.', 900, '55 минут'),
            ('Кардио микс', 'Интенсивная тренировка для сжигания калорий.', 1000, '45 минут'),
            ('Персональная тренировка', 'Индивидуальная работа с тренером.', 2000, '60 минут'),
        ]
        for title, description, price, duration in workouts:
            Workout.objects.get_or_create(title=title, defaults={'description': description, 'price': price, 'duration': duration, 'is_available': True})
        self.stdout.write(self.style.SUCCESS('Данные FitTime созданы. Admin / FitTimeAdmin'))
