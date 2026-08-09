from django.core.management.base import BaseCommand
from django.conf import settings
from django.contrib.auth.models import User


class Command(BaseCommand):

    def handle(self, *args, **options):
        if User.objects.count() == 0:
            username = "admin2"
            email = "admin2@a.com"
            password = "admin2"
            print('Creating default admin account (%s)' % email)
            admin = User.objects.create_superuser(email=email, username=username, password=password)
            admin.is_active = True
            admin.is_admin = True
            admin.save()
            # for user in settings.ADMINS:
            #     username = user[0].replace(' ', '')
            #     email = user[1]
            #     password = 'admin'
            #     print('Creating account for %s (%s)' % (username, email))
            #     admin = Account.objects.create_superuser(email=email, username=username, password=password)
            #     admin.is_active = True
            #     admin.is_admin = True
            #     admin.save()
        else:
            print('Admin accounts can only be initialized if no Accounts exist')(django-starterapp)