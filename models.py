from django.db import models
from django.contrib.auth.models import User
from datetime import time

class Si(models.Model):
    SPORT_CHOICES = [
        ('Cricket', 'Cricket'),
        ('Tennis', 'Tennis'),
        ('Volleyball', 'Volleyball'),
        ('Shuttle', 'Shuttle'),
        ('Basketball', 'Basketball'),
    ]
    BOOKING_TYPES = [
        ('Casual', 'Casual'),
        ('Tournament', 'Tournament'),
        ('Night', 'Night'),
        ('Mythic', 'Mythic'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    sport_type = models.CharField(max_length=20, choices=SPORT_CHOICES)
    booking_type = models.CharField(max_length=20, choices=BOOKING_TYPES, default='Casual')
    location = models.CharField(max_length=50, default='Turf A')
    date = models.DateField()
    start_time = models.TimeField(default=time(7,0))
    end_time = models.TimeField(default=time(8,0))
    status = models.CharField(max_length=20, default='Confirmed')
    price_per_hour = models.IntegerField(default=500)

    class Meta:
        unique_together = ('sport_type', 'date', 'start_time', 'end_time')
        ordering = ['-date', 'start_time']

    def __str__(self):
        return f"{self.sport_type} | {self.date} | {self.start_time}-{self.end_time} | {self.user.username}"
from datetime import time

from datetime import time

def default_start_time():
    return time(7, 0) 

def default_end_time():
    return time(8, 0)  
