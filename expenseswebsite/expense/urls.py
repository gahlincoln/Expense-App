from . import views
from django.urls import path
from django.views.decorators.csrf import csrf_exempt

urlpatterns = [
    path('', views.index, name='expenses'),
    path('add_expense/', views.add_expenses, name='add_expense'),
    path('edit_expense/<int:id>/', views.expense_edit, name='edit_expense'),
    path('delete_expense/<int:id>/', views.expense_delete, name='delete_expense'),
    path('search_expense/', views.search_expense, name='search_expense'),
    path('expense_category_summary/', views.expense_category_summary, name='expense_category_summary'),
    path('export_csv/', views.export_csv, name='export_csv'),
    path('export_excel/', views.export_excel, name='export_excel'),
    path('stats/', views.statsView, name='stats'),
    path('pieChart/', views.statsView, name='pieChart'),
    path('doughnut/', views.statsView, name='doughnut'),
]