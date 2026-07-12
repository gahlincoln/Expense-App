import email
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views import View
from django.http import JsonResponse
from django.contrib.auth.models import User
import json
from validate_email import validate_email
from django.core.exceptions import ValidationError
from django.contrib import messages
from django.core.mail import EmailMessage

from django.utils.encoding import force_bytes,force_str, DjangoUnicodeDecodeError
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.contrib.sites.shortcuts import get_current_site
from .utils import token_generator
from django.contrib import auth
from django.contrib.auth.tokens import PasswordResetTokenGenerator
import threading

# Create your views here.
class EmailThread(threading.Thread):
    def __init__(self, email):
        self.email = email
        threading.Thread.__init__(self)

    def run(self):
        self.email.send(fail_silently=False)


class UsernamevalidationView(View):
    def post(self, request):
        try:

            data = json.loads(request.body)
            username=data['username']


            if not username:
                return JsonResponse({'username_error': 'Username is required.'}, status=400)  # Return an error if username is empty
            if not username.isalnum():
                return JsonResponse({'username_error': 'Username should only contain alphanumeric characters.'}, status=400)
            if User.objects.filter(username=username).exists():
                return JsonResponse({'username_error': 'Username already exists.'}, status=400) 
            return JsonResponse({'username_valid': True})

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON data'}, status=400)
        
        except Exception as e:
            print(f"Error: {e}")
            return JsonResponse({'error': str(e)}, status=400)

 
        
class EmailvalidationView(View):
    def post(self, request):
        try:

            data = json.loads(request.body)
            email=data['email']

            if not email:
                return JsonResponse({'email_error': 'Email is required.'}, status=400)  # Return an error if email is empty
            if not validate_email(email):
                return JsonResponse({'email_error': 'Email is invalid'}, status=400)
            if User.objects.filter(email=email).exists():
                return JsonResponse({'email_error': 'Sorry, email is in use.'}, status=400) 
            return JsonResponse({'email_valid': True})

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON data'}, status=400)

        except Exception as e:
            print(f"Error: {e}")
            return JsonResponse({'error': str(e)}, status=400)
        

class PasswordvalidationView(View):
    def post(self, request):
        try:

            data = json.loads(request.body)
            password=data['password']

            if not password:
                return JsonResponse({'password_error': 'Password is required.'}, status=400)  # Return an error if email is empty
            if len(password) < 8:
                return JsonResponse({'password_error': 'Password must be at least 8 characters'}, status=400)
            return JsonResponse({'password_valid': True})

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON data'}, status=400)

        except Exception as e:
            print(f"Error: {e}")
            return JsonResponse({'error': str(e)}, status=400)


class RegistrationsView(View):
    def get(self, request):
        return render(request, 'authentication/register.html')

    def post(self, request):

        # messages.success(request, 'Success')

        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']

        context = {
            'fieldValues': request.POST
        }

        if not User.objects.filter(username=username).exists():
            if not User.objects.filter(email=email).exists():
                if len(password) < 6:
                    messages.error(request, 'Password too short')
                    return render(request, 'authentication/register.html', context)
                
                user = User.objects.create_user(username, email)
                user.set_password(password)
                user.is_active = False
                user.save()

                #path to view to verify user
                 # - getting domain we are on
                 # - relative url to verification
                 # - encode uid
                 # - token
                uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
                domain = get_current_site(request).domain
                link=reverse('activate',kwargs={'uidb64':uidb64, 'token': token_generator.make_token(user)})
                activate_url = 'http://'+domain+link
                email_subject = 'Activate your account'
                email_body = f'Dear {username},\n\nThank you for registering with our website.\n\n Kindly use the link below to verify account\n\n {activate_url}'
                email = EmailMessage(
                    email_subject,
                    email_body,
                    "Lincolnluiz56@gmail.com",
                    [email],
                    # ["bcc@example.com"],
                    # reply_to=["another@example.com"],
                    # headers={"Message-ID": "foo"},
                )

                EmailThread(email).start()
                email.send()
                messages.success(request, 'Account successful created')
                return render(request, 'authentication/register.html', context)
        return render(request, 'authentication/register.html')
    



class VerificationView(View):
    def get(self, request, uidb64, token):
        try:
            # Decode and get the user
            id = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=id)

            # Check if the token is valid
            if not token_generator.check_token(user, token):
                # If invalid token, redirect with a message
                return redirect('login' + '?message=user already activated')

            # If the user is already active, just redirect to login
            if user.is_active:
                return redirect('login')

            # Activate the user
            user.is_active = True
            user.save()

            # Show a success message and redirect to login
            messages.success(request, 'Account activated successfully')
            return redirect('login')

        except User.DoesNotExist:
            # Handle the case where the user does not exist
            messages.error(request, 'Invalid activation link')
            return redirect('login')
        except Exception as ex:
            # Log or handle other unexpected exceptions
            messages.error(request, 'Account already activated')
            return redirect('login')
    

class LoginView(View):
    def get(self, request):
        return render(request, 'authentication/login.html')
    
    def post(self, request):
        username = request.POST['username']
        password = request.POST['password']

        if username and password: 
            user = auth.authenticate(username=username, password=password)
            if user is not None:
                if user.is_active:
                    auth.login(request, user)
                    messages.success(request, f'Welcom, {username}, you are now logged in ')
                    return redirect('expenses')
                else:
                    messages.error(request, 'Account not active, please check your email')
                    return render(request, 'authentication/login.html')
            else:
                messages.error(request, 'Invalid username or password')
                return render(request, 'authentication/login.html')
        else: 
            messages.error(request, 'Please fill out all fields')
            return render(request, 'authentication/login.html')    



class LogoutView(View):
    def post(self, request):
        auth.logout(request)
        messages.success(request, 'You have been logged out')
        return redirect('login')
    

class RequestPasswordResetEmail(View):
    def get(self, request):
        return render(request, 'authentication/reset_password.html')
    
    def post(self, request):

        email = request.POST['email']
        context ={
            'fieldValues': request.POST
        }

        if not validate_email(email):
            messages.error(request, 'Invalid email')
            return render(request, 'authentication/reset_password.html',context)

        user=User.objects.filter(email=email).first()
        if user:
            uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
            domain = get_current_site(request).domain
            link=reverse('reset-user-password',kwargs={'uidb64':uidb64, 'token': token_generator.make_token(user)})
            reset_url = 'http://'+domain+link
            email_subject = 'Password Reset Instructions'
            email_body = f'Dear {user.username},\n\n Please click the link below to reset your password\n\n {reset_url}'
            email = EmailMessage(
                email_subject,
                email_body,
                "Lincolnluiz56@gmail.com",
                [email],
                    # ["bcc@example.com"],
                    # reply_to=["another@example.com"],
                    # headers={"Message-ID": "foo"},
                )

            EmailThread(email).start()
            email.send()
        messages.success(request,'A mail has been sent to you to reset your password.')
        return render(request, 'authentication/reset_password.html', context)
    

class CompletePasswordReset(View):
    def get(self, request, uidb64, token):

        context = {
            'uidb64': uidb64,
            'token': token
        }

        try:
            user_id = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=user_id)
            
            if not PasswordResetTokenGenerator().check_token(user, token):
                messages.info(request, 'Password link is invalid, please request a new one')
                return render(request, 'authentication/reset_password.html')
        except Exception as identifier:
            messages.info(request, 'Something went wrong,try again!!')

        return render(request, 'authentication/set_newpassword.html',context)
    
    def post(self, request, uidb64, token):
        token = token_generator.make_token(user)
        context = {
            'uidb64': uidb64,
            'token': token
        }

        password=request.POST['password']
        password2=request.POST['password2']

        if password != password2:
            messages.error(request, 'Passwords do not match')
            return render(request, 'authentication/set_newpassword.html',context)

        if len(password) < 6:
            messages.error(request, 'Password should be at least 6 characters')
            return render(request, 'authentication/set_newpassword.html',context)
        try:
            user_id = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=user_id)
            user.set_password(password)
            user.save()
            messages.success(request, 'Password reset successful')
            return redirect('login')
        except Exception as identifier:
            messages.info(request, 'Something went wrong,try again!!')
            return render(request, 'authentication/set_newpassword.html')

        

        
    
        #return render(request, 'authentication/set_newpassword.html')