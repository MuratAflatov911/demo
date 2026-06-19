from django.conf import settings
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField('Имя', max_length=80)
    phone = models.CharField('Телефон', max_length=18)

    def __str__(self):
        return self.name


class Workout(models.Model):
    title = models.CharField('Название', max_length=120)
    description = models.TextField('Описание')
    price = models.PositiveIntegerField('Стоимость')
    duration = models.CharField('Длительность', max_length=40)
    is_available = models.BooleanField('Доступна', default=True)

    def __str__(self):
        return self.title


class Booking(models.Model):
    class VisitType(models.TextChoices):
        FIRST = 'first', 'Первичное'
        REPEAT = 'repeat', 'Повторное'

    class Status(models.TextChoices):
        NEW = 'new', 'Новая'
        CONFIRMED = 'confirmed', 'Подтверждена'
        CLIENT_CAME = 'client_came', 'Клиент посетил тренировку'
        FINISHED = 'finished', 'Тренировка проведена'
        CANCELED = 'canceled', 'Отменена'

    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    workout = models.ForeignKey(Workout, on_delete=models.PROTECT)
    visit_at = models.DateTimeField('Дата и время')
    visit_type = models.CharField('Тип посещения', max_length=20, choices=VisitType.choices)
    comment = models.TextField('Комментарий', blank=True)
    status = models.CharField('Статус', max_length=30, choices=Status.choices, default=Status.NEW)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-visit_at']

    def __str__(self):
        return f'{self.client.username}: {self.workout} - {self.get_status_display()}'
