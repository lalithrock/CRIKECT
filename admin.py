from django.contrib import admin
from .models import Si

@admin.register(Si)
class SiAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'name', 'sport_type', 'date', 'start_time', 'end_time', 'status')
    list_filter = ('sport_type', 'status', 'date')
    search_fields = ('name', 'email', 'phone', 'user__username')
    ordering = ('-date', 'start_time')
