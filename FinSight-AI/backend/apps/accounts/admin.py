from django.contrib import admin
from .models import User, Role, Permission, LoginHistory, UserSession
admin.site.register([User, Role, Permission, LoginHistory, UserSession])
