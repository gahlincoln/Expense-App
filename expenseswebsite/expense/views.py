from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import login_required
import xlwt

from userpreferences.models import UserPreference
from .models import Category, Expense
from django.core.paginator import Paginator
import json
from django.http import JsonResponse, HttpResponse
from django.utils.timezone import now
from datetime import datetime
import csv
# Create your views here.


def search_expense(request):
    if request.method == 'POST':
        # Get search term from the body of the request
        search_str = json.loads(request.body).get('searchText')

        # Build query for matching the search term
        expenses = Expense.objects.filter(
            amount__istartswith=search_str, owner=request.user
        ) | Expense.objects.filter(
            date__istartswith=search_str, owner=request.user
        ) | Expense.objects.filter(
            description__icontains=search_str, owner=request.user
        ) | Expense.objects.filter(
            category__icontains=search_str, owner=request.user
        )

        # Convert the queryset to a list of dictionaries (values) and return as JSON
        data = expenses.values()  # You may specify which fields to return in the values()
        
        # Return the data as a JsonResponse
        return JsonResponse(list(data), safe=False)

    return JsonResponse({"error": "Invalid request method"}, status=400)
@login_required(login_url='/authentication/login/')  # Redirect to login page if user is not logged in.
def index(request):
    categories = Category.objects.all()
    expenses = Expense.objects.filter(owner=request.user).order_by('-date')
    # Pagination in Django
    paginator= Paginator(expenses, 4)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    user_preference, created = UserPreference.objects.get_or_create(user=request.user)
    currency = user_preference.currency  # Access currency from the UserPreference object


    context = {
        'expenses': expenses,
        'page_obj': page_obj,
        'currency': currency,  # Get the user's currency preference
    }
    response = render(request, 'expenses/index.html', context)
    # Prevent caching of the page for logged-out users
    response['Cache-Control'] = 'no-store'
    return response

@login_required(login_url='/authentication/login/')  # Redirect to login page if user is not logged in.
def add_expenses(request):
    categories = Category.objects.all()
    context = {
        'categories':categories,
        'fieldValues': request.POST
        }
    if request.method == 'GET':
        return render(request, 'expenses/add_expense.html',context)
    

    if request.method == 'POST':
    
        amount = request.POST.get('amount')
        description = request.POST.get('description')
        date = request.POST.get('expense_date')
        category = request.POST.get('category')

        if not amount:
            messages.error(request, 'Amount field is required')
            return render(request, 'expenses/add_expense.html', context)
        
        if not description: 
            messages.error(request, 'Description field is required')
            return render(request, 'expenses/add_expense.html', context)
        
        Expense.objects.create(owner=request.user,amount=amount, description=description,date=date, category= category)
        messages.success(request, 'Expense saved successfully')
        return redirect('expenses')

@login_required(login_url='/authentication/login/')  # Redirect to login page if user is not logged in.
def expense_edit(request, id):
    # Get the expense object or return a 404 error if it doesn't exist
    expense = Expense.objects.get(pk=id)
    expense_date = expense.date if expense.date else now().date()
    
    # Get all categories for the category dropdown
    categories = Category.objects.all()
    context = {
        'categories':categories,
        'expense': expense,
        'fieldValues': expense,
        'expense_date': expense_date,	
        }
    
    if request.method == 'GET':
        # If GET request, render the form with the existing data
        return render(request, 'expenses/edit_expense.html', context)

    # Check if the request method is POST (form submission)
    if request.method == 'POST':
        # Get the form data from the POST request
        amount = request.POST.get('amount')
        description = request.POST.get('description')
        date = request.POST.get('expense_date')
        category = request.POST.get('category')

        # Basic validation: check that the required fields are not empty
        if not amount:
            messages.error(request, 'Amount field is required')
            return render(request, 'expenses/add_expense.html', context)
        
        if not description: 
            messages.error(request, 'Description field is required')
            return render(request, 'expenses/add_expense.html', context)
        
        # Update the expense object with the new data
        expense.owner = request.user
        expense.amount = amount
        expense.description = description
        expense.date = date
        expense.category = category  # Update the category field
        expense.save()

        # Provide success feedback
        messages.success(request, 'Expense updated successfully!')
        return redirect ('expenses')

    # If GET request, just render the form with the existing data
    return render(request, 'expenses/edit_expense.html', {
        'categories': categories,
        'expense': expense,
    })


@login_required(login_url='/authentication/login/')  # Redirect to login page if user is not logged in.
def expense_delete(request, id):
    # Get the expense object or return a 404 error if it doesn't exist
    expense = Expense.objects.get(pk=id)
    expense.delete()
    messages.success(request, 'Expense deleted successfully!')
    return redirect('expenses')


def expense_category_summary(request):
    # Get today's date and 6 months ago
    todays_date = datetime.date.today()
    six_months_ago = todays_date - datetime.timedelta(days=30*6)

    # Filter the expenses within the last 6 months for the logged-in user
    expenses = Expense.objects.filter(owner=request.user, date__gte=six_months_ago, date__lte=todays_date)

    # Create a dictionary to store the total amount for each category
    finalrep = {}

    # Loop through all the expenses and aggregate by category
    for expense in expenses:
        category = expense.category
        # Accumulate the total amount for each category
        if category in finalrep:
            finalrep[category] += expense.amount
        else:
            finalrep[category] = expense.amount

    # Return the result as a JSON response
    return JsonResponse({'expense_category_data': finalrep}, safe=False)
    



def statsView(request):
    return render(request, 'expenses/stats.html')



def export_csv(request):
    # Get the current date and time and format it to avoid any issues with filename
    now = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename=Expenses_{now}.csv'

    writer = csv.writer(response)
    writer.writerow(['Amount', 'Description', 'Category', 'Date'])

    # Fetch the expenses for the logged-in user
    expenses = Expense.objects.filter(owner=request.user)

    # Write each expense record to the CSV file
    for expense in expenses:
        writer.writerow([expense.amount, expense.description, expense.category, expense.date])

    return response



def export_excel(request):
    now = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = f'attachment; filename=Expenses_{now}.xls'

    wb = xlwt.Workbook(encoding='utf-8')
    ws = wb.add_sheet('Expenses')
    row_num = 0
    font_style = xlwt.XFStyle()
    font_style.font.bold = True

    columns = ['Amount', 'Description', 'Category', 'Date']

    # Writing header
    for col_num in range(len(columns)):
        ws.write(row_num, col_num, columns[col_num], font_style)

    font_style = xlwt.XFStyle()  # Reset font style for data rows

    # Fetch the expense data
    rows = Expense.objects.filter(owner=request.user).values_list('amount', 'description', 'category', 'date')

    # Write rows of data
    for row in rows: 
        row_num += 1
        for col_num in range(len(row)):
            ws.write(row_num, col_num, str(row[col_num]), font_style)  # Corrected 'nol_num' to 'col_num'

    # Save the workbook and return response
    wb.save(response)

    return response