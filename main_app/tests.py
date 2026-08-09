from datetime import date

from allauth.account.models import EmailAddress
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import UserProfile

User = get_user_model()


class UserProfileViewTests(TestCase):
    password = "test-password-123"

    def setUp(self):
        self.user = User.objects.create_user(
            username="profile-user",
            email="old@example.com",
            password=self.password,
        )
        self.url = reverse("user_profile")

    def profile_data(self, **overrides):
        data = {
            "account-first_name": "Jamie",
            "account-last_name": "Taylor",
            "account-email": "new@example.com",
            "profile-phone_number": "+1 212 555 0199",
            "profile-birth_date": "1990-05-06",
        }
        data.update(overrides)
        return data

    def test_profile_requires_authentication(self):
        response = self.client.get(self.url)

        self.assertRedirects(
            response,
            f"{reverse('account_login')}?next={self.url}",
        )

    def test_get_creates_profile_for_existing_user_and_displays_forms(self):
        self.client.force_login(self.user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "main_app/user_profile.html")
        self.assertTrue(UserProfile.objects.filter(user=self.user).exists())
        self.assertContains(response, 'name="account-email"')
        self.assertContains(response, 'name="profile-phone_number"')
        self.assertContains(
            response,
            "Used to sign in and cannot be changed here.",
        )

    def test_valid_post_updates_user_profile_and_primary_allauth_email(self):
        old_address = EmailAddress.objects.create(
            user=self.user,
            email=self.user.email,
            primary=True,
            verified=True,
        )
        self.client.force_login(self.user)

        response = self.client.post(self.url, self.profile_data(), follow=True)

        self.assertRedirects(response, self.url)
        self.assertContains(response, "Your profile has been updated.")

        self.user.refresh_from_db()
        profile = UserProfile.objects.get(user=self.user)
        old_address.refresh_from_db()

        self.assertEqual(self.user.first_name, "Jamie")
        self.assertEqual(self.user.last_name, "Taylor")
        self.assertEqual(self.user.email, "new@example.com")
        self.assertEqual(profile.phone_number, "+1 212 555 0199")
        self.assertEqual(profile.birth_date, date(1990, 5, 6))
        self.assertEqual(old_address.email, "new@example.com")
        self.assertTrue(old_address.primary)
        self.assertFalse(old_address.verified)

    def test_valid_post_creates_primary_allauth_email_when_missing(self):
        self.client.force_login(self.user)

        response = self.client.post(self.url, self.profile_data())

        self.assertRedirects(response, self.url)
        address = EmailAddress.objects.get(user=self.user)
        self.assertEqual(address.email, "new@example.com")
        self.assertTrue(address.primary)

    def test_duplicate_user_email_is_rejected_without_partial_update(self):
        User.objects.create_user(
            username="another-user",
            email="TAKEN@example.com",
            password=self.password,
        )
        profile = UserProfile.objects.create(
            user=self.user,
            phone_number="original",
        )
        self.client.force_login(self.user)

        response = self.client.post(
            self.url,
            self.profile_data(**{"account-email": "taken@example.com"}),
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "An account already exists with this email address.",
        )
        self.user.refresh_from_db()
        profile.refresh_from_db()
        self.assertEqual(self.user.email, "old@example.com")
        self.assertEqual(profile.phone_number, "original")

    def test_email_owned_by_another_allauth_account_is_rejected(self):
        other_user = User.objects.create_user(
            username="allauth-user",
            email="different@example.com",
            password=self.password,
        )
        EmailAddress.objects.create(
            user=other_user,
            email="reserved@example.com",
            primary=True,
        )
        self.client.force_login(self.user)

        response = self.client.post(
            self.url,
            self.profile_data(**{"account-email": "RESERVED@example.com"}),
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "An account already exists with this email address.",
        )
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "old@example.com")

    def test_invalid_birth_date_has_linked_accessibility_attributes(self):
        self.client.force_login(self.user)

        response = self.client.post(
            self.url,
            self.profile_data(**{"profile-birth_date": "not-a-date"}),
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'aria-invalid="true"')
        self.assertContains(
            response,
            'aria-describedby="id_profile-birth_date_errors"',
        )
        self.assertContains(
            response,
            'id="id_profile-birth_date_errors"',
        )

    def test_hamburger_menu_links_to_profile(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("dashboard"))

        self.assertContains(response, f'href="{self.url}"')
        self.assertContains(response, "User Profile")