from django.db import models

# Create your models here.
class Citizen(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password=models.CharField(max_length=100)


class Report(models.Model):
    LOCATION_TYPES = [
        ('village', 'Village'),
        ('city', 'City'),
    ]

    name = models.CharField(max_length=100)
    location = models.CharField(max_length=200)
    problem_image = models.ImageField(upload_to='problem_images/', null=True, blank=True)
    location_type = models.CharField(max_length=10, choices=LOCATION_TYPES, default='village')
    problem_faced = models.CharField(max_length=200)
    problem_description = models.TextField()
    department = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.problem_faced}"

    