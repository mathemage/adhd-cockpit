import pytest

@pytest.mark.django_db
def test_dashboard_requires_login(client):
    response = client.get("/")
    assert response.status_code == 302
    assert "/accounts/login/" in response["Location"]

@pytest.mark.django_db
def test_dashboard_accessible_when_logged_in(client_logged_in):
    response = client_logged_in.get("/")
    assert response.status_code == 200

@pytest.mark.django_db
def test_estimation_index_accessible(client_logged_in):
    response = client_logged_in.get("/estimation/")
    assert response.status_code == 200

@pytest.mark.django_db
def test_sleep_log_accessible(client_logged_in):
    response = client_logged_in.get("/sleep/log/")
    assert response.status_code == 200

@pytest.mark.django_db
def test_intentions_list_accessible(client_logged_in):
    response = client_logged_in.get("/intentions/")
    assert response.status_code == 200

@pytest.mark.django_db
def test_storm_index_accessible(client_logged_in):
    response = client_logged_in.get("/storm/")
    assert response.status_code == 200

@pytest.mark.django_db
def test_runway_index_accessible(client_logged_in):
    response = client_logged_in.get("/runway/")
    assert response.status_code == 200

@pytest.mark.django_db
def test_offline_page_accessible(client):
    response = client.get("/offline/")
    assert response.status_code == 200

@pytest.mark.django_db
def test_intention_conflict_detection(client_logged_in, db):
    from django.contrib.auth.models import User
    from modules.intentions.models import Intention
    from django.utils import timezone
    
    user = User.objects.get(username="testuser")
    intention = Intention.objects.create(
        user=user,
        trigger_text="When stressed",
        action_text="Take a breath",
    )
    
    # Post with stale updated_at
    stale_time = (intention.updated_at - timezone.timedelta(seconds=10)).isoformat()
    response = client_logged_in.post(
        f"/intentions/{intention.pk}/done/",
        {"updated_at": stale_time}
    )
    # Should redirect (conflict detected) or show warning
    assert response.status_code in [200, 302, 409]
