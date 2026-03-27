from django.contrib import admin
from .models import UserProfile, TransactionCode, PointLog

admin.site.register(UserProfile)
admin.site.register(TransactionCode)
admin.site.register(PointLog)