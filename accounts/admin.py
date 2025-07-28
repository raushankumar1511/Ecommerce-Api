from django.contrib import admin

from .models.address import Address
from .models.user import User

# Register your models here.
admin.site.register(User)
admin.site.register(Address)
