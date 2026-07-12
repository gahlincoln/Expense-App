from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from userpreferences.models import UserPreference
from .models import Source, Income
from django.core.paginator import Paginator
import json
from django.http import JsonResponse
from django.utils.timezone import now
from django.db.models import Q

# Create your views here.
@login_required(login_url='/authentication/login/')  # Redirect to login page if user is not logged in.
def index(request):
    categories = Source.objects.all()
    income = Income.objects.filter(owner=request.user)
    # Pagination in Django
    paginator= Paginator(income, 4)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    currency = UserPreference.objects.get(user=request.user).currency
    context = {
        'income': income,
        'page_obj': page_obj,
        'currency': currency,  # Get the user's currency preference
    }
    response = render(request, 'income/index.html', context)
    # Prevent caching of the page for logged-out users
    response['Cache-Control'] = 'no-store'
    return response

@login_required(login_url='/authentication/login/')  # Redirect to login page if user is not logged in.
def add_income(request):
    sources = Source.objects.all()
    context = {
        'sources': sources,
        'fieldValues': request.POST
        }
    if request.method == 'GET':
        return render(request, 'income/add_income.html',context)
    

    if request.method == 'POST':
    
        amount = request.POST.get('amount')
        description = request.POST.get('description')
        date = request.POST.get('income_date')
        source = request.POST.get('source')

        if not amount:
            messages.error(request, 'Amount field is required')
            return render(request, 'income/add_income.html', context)
        
        if not description: 
            messages.error(request, 'Description field is required')
            return render(request, 'income/add_income.html', context)
        
        Income.objects.create(owner=request.user,amount=amount, description=description,date=date, source= source)
        messages.success(request, 'Income saved successfully')
        return redirect('income')


@login_required(login_url='/authentication/login/')  # Redirect to login page if user is not logged in.
def income_edit(request, id):
    # Get the expense object or return a 404 error if it doesn't exist
    income = Income.objects.get(pk=id)
    income_date = income.date if income.date else now().date()
    
    # Get all categories for the category dropdown
    sources = Source.objects.all()
    context = {
        'sources':sources,
        'income': income,
        'fieldValues': income,
        'income_date': income_date,	
        }
    
    if request.method == 'GET':
        # If GET request, render the form with the existing data
        return render(request, 'income/edit_income.html', context)

    # Check if the request method is POST (form submission)
    if request.method == 'POST':
        # Get the form data from the POST request
        amount = request.POST.get('amount')
        description = request.POST.get('description')
        date = request.POST.get('income_date')
        source = request.POST.get('source')

        # Basic validation: check that the required fields are not empty
        if not amount:
            messages.error(request, 'Amount field is required')
            return render(request, 'income/add_income.html', context)
        
        if not description: 
            messages.error(request, 'Description field is required')
            return render(request, 'income/add_income.html', context)
        
        # Update the expense object with the new data
        income.owner = request.user
        income.amount = amount
        income.description = description
        income.date = date
        income.source= source  # Update the category field
        income.save()

        # Provide success feedback
        messages.success(request, 'Expense updated successfully!')
        return redirect ('income')

    # If GET request, just render the form with the existing data
    return render(request, 'income/edit_income.html', {
        'categories': source,
        'expense': income,
    })

@login_required(login_url='/authentication/login/')  # Redirect to login page if user is not logged in.
def income_delete(request, id):
    # Get the expense object or return a 404 error if it doesn't exist
    expense = Income.objects.get(pk=id)
    expense.delete()
    messages.success(request, 'Record deleted successfully!')
    return redirect('income')



def search_income(request):
    if request.method == 'POST':
        try:
            # Get search term from the body of the request
            search_str = json.loads(request.body).get('searchText', '')

            # If search_str is empty, return an empty list
            if not search_str:
                return JsonResponse([], safe=False)

            # Build the query using Q objects for OR logic
            incomes = Income.objects.filter(
                Q(amount__istartswith=search_str) |
                Q(date__istartswith=search_str) |
                Q(description__icontains=search_str) |
                Q(source__icontains=search_str),
                owner=request.user  # Ensure the query is scoped to the current user
            )

            # Convert the queryset to a list of dictionaries (values)
            data = incomes.values('amount', 'source', 'description', 'date')  # Specify the fields you want

            # Return the data as a JsonResponse
            return JsonResponse(list(data), safe=False)

        except json.JSONDecodeError:
            # Handle invalid JSON error
            return JsonResponse({"error": "Invalid JSON format"}, status=400)
        except Exception as e:
            # General error handling
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Invalid request method"}, status=400)