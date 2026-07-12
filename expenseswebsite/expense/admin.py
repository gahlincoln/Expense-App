from django.contrib import admin

# Register your models here.
from .models import Expense, Category 

class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('category', 'amount', 'date', 'owner')
    search_fields = ('category', 'amount', 'date', 'owner')

admin.site.register(Expense,ExpenseAdmin)
admin.site.register(Category)