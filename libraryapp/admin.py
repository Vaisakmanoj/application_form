from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Rental

class RentalAdmin(admin.ModelAdmin):
    list_display = ('book', 'rental_date', 'return_date', 'returned', 'reported_damage_or_lost', 'fine')
    # Other admin settings...

admin.site.register(Rental, RentalAdmin)
