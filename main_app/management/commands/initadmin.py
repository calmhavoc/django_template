from django.core.management.base import BaseCommand
from django.conf import settings
from django.contrib.auth.models import User
import os
from dotenv import load_dotenv

load_dotenv(override=True)


class Command(BaseCommand):

    def handle(self, *args, **options):
        if User.objects.count() == 0:
            username = os.getenv("DJANGO_SUPERUSER_USERNAME","admin727")
            email = os.getenv("DJANGO_SUPERUSER_EMAIL","admin727@a.com")
            password = os.getenv("DJANGO_SUPERUSER_PASSWORD","admin727")
            print(f'Creating default admin account {username},{email}')
            admin = User.objects.create_superuser(email=email, username=username, password=password)
            admin.is_active = True
            admin.is_admin = True
            admin.save()
        else:
            raise('Admin accounts can only be initialized if no Accounts exist')