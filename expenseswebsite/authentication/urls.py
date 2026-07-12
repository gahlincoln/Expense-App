
from django.urls import path
from .views import CompletePasswordReset, EmailvalidationView, LoginView, LogoutView, PasswordvalidationView, RegistrationsView, RequestPasswordResetEmail, UsernamevalidationView, VerificationView
from django.views.decorators.csrf import csrf_exempt

urlpatterns = [
    path('validate-username/', csrf_exempt(UsernamevalidationView.as_view()), name='validate-username'),  # Login functionality not included in this example. Use Django's built-in authentication system.  # Django's built-in authentication system is a good start, but you may want to customize it further.  # For example, you could add email verification, password reset, and other security features.  # You could also use a third-party library like django-allauth for a more comprehensive authentication system.  #
    path('validate-email/', csrf_exempt(EmailvalidationView.as_view()), name='validate-email'),  # Login functionality not included in this example. Use Django's built-in authentication system.  # Django's built-in authentication system is a good start, but you may want to customize it further.  # For example, you could add email verification, password reset, and other security features.  # You could also use a third-party library like django-allauth for a more comprehensive authentication system.  #
    path('validate-password/', csrf_exempt(PasswordvalidationView.as_view()), name='validate-password'),  # Login functionality not included in this example. Use Django's built-in authentication system.  # Django's built-in authentication system is a good start, but you may want to customize it further.  # For example, you could add email verification, password reset, and other security features.  # You could also use a third-party library like django-allauth for a more comprehensive authentication system.  #
    path('activate/<uidb64>/<token>', csrf_exempt(VerificationView.as_view()), name='activate'),  # Login functionality not included in this example. Use Django's built-in authentication system.  # Django's built-in authentication system is a good start, but you may want to customize it further.  # For example, you could add email verification, password reset, and other security features.  # You could also use a third-party library like django-allauth for a more comprehensive authentication system.  #
    path('register/', RegistrationsView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('request-reset-link/',RequestPasswordResetEmail.as_view(), name='request-password'),
    path('reset-user-password/<uidb64>/<token>',CompletePasswordReset.as_view(), name='reset-user-password'),
    # path('set_newpassword/', views.index, name='set_newpassword'),
]