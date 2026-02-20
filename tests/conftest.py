import pytest
from django.contrib.auth.models import User

@pytest.fixture
def user(db):
    return User.objects.create_user(username="testuser", password="testpass123")

@pytest.fixture
def client_logged_in(client, user):
    client.login(username="testuser", password="testpass123")
    return client
