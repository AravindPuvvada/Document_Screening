import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Document_Screening_pro.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()
username = os.environ.get('SUPERADMIN_USERNAME', 'admin')
email = os.environ.get('SUPERADMIN_EMAIL', 'admin@example.com')
password = os.environ.get('SUPERADMIN_PASSWORD', 'adminpassword123')

if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(username=username, email=email, password=password)
    print(f"Superadmin user '{username}' created successfully with password '{password}'!")
else:
    user = User.objects.get(username=username)
    user.set_password(password)
    user.is_superuser = True
    user.is_staff = True
    user.save()
    print(f"Superadmin user '{username}' updated with password '{password}'!")
