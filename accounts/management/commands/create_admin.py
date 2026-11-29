from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from getpass import getpass

User = get_user_model()


class Command(BaseCommand):
    help = "Create an initial admin account"

    def handle(self, *args, **options):
        username = input("Username: ")
        email = input("Email: ")
        password = getpass("Password: ")

        if User.objects.filter(username=username).exists():
            self.stdout.write(
                self.style.ERROR("This username already exists.")
            )
            return

        User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
            role="admin",
        )

        self.stdout.write(
            self.style.SUCCESS("Admin account created successfully.")
        )