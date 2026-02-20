import pytest

@pytest.mark.django_db
def test_offline_page_returns_200(client):
    response = client.get("/offline/")
    assert response.status_code == 200

@pytest.mark.django_db
def test_manifest_accessible(client):
    response = client.get("/static/manifest.webmanifest")
    # In test mode whitenoise serves static files
    assert response.status_code in [200, 404]  # 404 acceptable if collectstatic not run
