from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from .models import UserProfile
import json
import re

# Create your views here.

def validate_phone_number(phone_number):
    """Validate phone number format"""
    # Basic phone number validation (adjust regex as needed)
    phone_regex = re.compile(r'^\+?1?\d{9,15}$')
    return bool(phone_regex.match(phone_number))

def validate_password(password):
    """Validate password strength"""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter."
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter."
    if not re.search(r'\d', password):
        return False, "Password must contain at least one number."
    return True, ""

@csrf_exempt
def register(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            name = data.get('name', '').strip()
            email = data.get('email', '').strip()
            phone_number = data.get('phone_number', '').strip()
            password = data.get('password', '')
            confirm_password = data.get('confirm_password', '')
            role = data.get('role', 'student')
            
            # Validation
            if not all([name, email, phone_number, password, confirm_password]):
                return JsonResponse({'error': 'All fields are required.'}, status=400)
            
            # Name validation
            if len(name) < 2:
                return JsonResponse({'error': 'Name must be at least 2 characters long.'}, status=400)
            
            # Email validation
            try:
                validate_email(email)
            except ValidationError:
                return JsonResponse({'error': 'Please enter a valid email address.'}, status=400)
            
            # Phone number validation
            if not validate_phone_number(phone_number):
                return JsonResponse({'error': 'Please enter a valid phone number.'}, status=400)
            
            # Password validation
            is_valid_password, password_error = validate_password(password)
            if not is_valid_password:
                return JsonResponse({'error': password_error}, status=400)
            
            # Confirm password validation
            if password != confirm_password:
                return JsonResponse({'error': 'Passwords do not match.'}, status=400)
            
            # Role validation
            if role not in ['student', 'admin']:
                return JsonResponse({'error': 'Invalid role selected.'}, status=400)
            
            # Check if email already exists
            if UserProfile.objects.filter(email=email).exists():
                return JsonResponse({'error': 'Email already registered.'}, status=400)
            
            # Check if username (name) already exists
            if UserProfile.objects.filter(name=name).exists():
                return JsonResponse({'error': 'Username already exists.'}, status=400)
            
            # Create user
            user = UserProfile.objects.create(
                name=name,
                email=email,
                phone_number=phone_number,
                password=password,
                role=role
            )
            
            return JsonResponse({
                'message': 'User registered successfully.',
                'user': {
                    'id': user.id,
                    'name': user.name,
                    'email': user.email,
                    'role': user.role
                }
            })
            
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON data.'}, status=400)
        except Exception as e:
            return JsonResponse({'error': 'An error occurred during registration.'}, status=500)
    
    return JsonResponse({'error': 'Invalid request method.'}, status=405)

@csrf_exempt
def login(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            email = data.get('email', '').strip()
            password = data.get('password', '')
            
            if not all([email, password]):
                return JsonResponse({'error': 'Email and password required.'}, status=400)
            
            # Email validation
            try:
                validate_email(email)
            except ValidationError:
                return JsonResponse({'error': 'Please enter a valid email address.'}, status=400)
            
            try:
                user = UserProfile.objects.get(email=email)
                if user.password == password:
                    return JsonResponse({
                        'message': 'Login successful.',
                        'user': {
                            'id': user.id,
                            'name': user.name,
                            'email': user.email,
                            'role': user.role
                        }
                    })
                else:
                    return JsonResponse({'error': 'Invalid credentials.'}, status=401)
            except UserProfile.DoesNotExist:
                return JsonResponse({'error': 'Invalid credentials.'}, status=401)
                
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON data.'}, status=400)
        except Exception as e:
            return JsonResponse({'error': 'An error occurred during login.'}, status=500)
    
    return JsonResponse({'error': 'Invalid request method.'}, status=405)
