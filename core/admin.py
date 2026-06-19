from django.contrib import admin
from .models import Booking, Profile, Workout

admin.site.register(Profile)
admin.site.register(Workout)
admin.site.register(Booking)
