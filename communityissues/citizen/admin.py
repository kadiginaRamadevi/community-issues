from django.contrib import admin
from .models import Citizen, Report

# Register your models here.
admin.site.register(Citizen)
admin.site.register(Report)