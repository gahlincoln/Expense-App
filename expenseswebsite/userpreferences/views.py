from django.shortcuts import redirect, render
import os
import json
from django.conf import settings
from .models import UserPreference
from django.contrib import messages

# Create your views here.
def index(request):
    currency_data = []

    # Load currency data from the JSON file
    file_path = os.path.join(settings.BASE_DIR, 'currencies.json')
    with open(file_path, 'r') as file:
        data = json.load(file)
        for k, v in data.items():
            currency_data.append({'name': k, 'value': v})

    # Check if the user already has preferences
    try:
        user_preferences = UserPreference.objects.get(user=request.user)
        exists = True
    except UserPreference.DoesNotExist:
        user_preferences = None
        exists = False

    if request.method == 'GET':
        # Render the page with the available currencies
        return render(request, 'preferences/index.html', {'currencies': currency_data, 'user_preference': user_preferences})

    else:
        # Handle the form submission
        currency = request.POST['currency']
        
        if exists:
            # Update the user's existing preferences
            user_preferences.currency = currency
            user_preferences.save()
            messages.success(request, 'Your changes have been saved.')
        else:
            # Create new user preferences if they don't exist
            UserPreference.objects.create(user=request.user, currency=currency)
            messages.success(request, 'Your changes have been saved.')

        # After saving, render the page with the updated currencies
        return redirect('preferences')
