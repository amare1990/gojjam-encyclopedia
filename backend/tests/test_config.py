import pytest

from app.config import Settings


def test_development_environment_accepts_default_secret():
    settings = Settings()
    settings.ENVIRONMENT = "development"
    settings.SECRET_KEY = "development-secret"

    settings.validate()


def test_production_rejects_default_secret():
    settings = Settings()
    settings.ENVIRONMENT = "production"
    settings.SECRET_KEY = "development-secret"

    with pytest.raises(ValueError, match="explicitly configured"):
        settings.validate()


def test_production_rejects_short_secret():
    settings = Settings()
    settings.ENVIRONMENT = "production"
    settings.SECRET_KEY = "short-secret"

    with pytest.raises(ValueError, match="at least 32 characters"):
        settings.validate()


def test_production_accepts_strong_secret():
    settings = Settings()
    settings.ENVIRONMENT = "production"
    settings.SECRET_KEY = "a" * 64

    settings.validate()


def test_invalid_environment_is_rejected():
    settings = Settings()
    settings.ENVIRONMENT = "testing"

    with pytest.raises(ValueError, match="ENVIRONMENT"):
        settings.validate()


def test_non_positive_token_expiration_is_rejected():
    settings = Settings()
    settings.ACCESS_TOKEN_EXPIRE_MINUTES = 0

    with pytest.raises(ValueError, match="greater than zero"):
        settings.validate()

@pytest.mark.parametrize(
    ("setting_name", "value", "expected_error"),
    [
        (
            "MONGODB_CONNECT_TIMEOUT_MS",
            0,
            "MONGODB_CONNECT_TIMEOUT_MS",
        ),
        (
            "MONGODB_SERVER_SELECTION_TIMEOUT_MS",
            0,
            "MONGODB_SERVER_SELECTION_TIMEOUT_MS",
        ),
        (
            "MONGODB_MAX_POOL_SIZE",
            0,
            "MONGODB_MAX_POOL_SIZE",
        ),
        (
            "MONGODB_MIN_POOL_SIZE",
            -1,
            "MONGODB_MIN_POOL_SIZE",
        ),
    ],
)
def test_invalid_mongodb_settings_are_rejected(
    setting_name,
    value,
    expected_error,
):
    settings = Settings()
    setattr(settings, setting_name, value)

    with pytest.raises(ValueError, match=expected_error):
        settings.validate()


def test_mongodb_min_pool_size_cannot_exceed_max_pool_size():
    settings = Settings()
    settings.MONGODB_MAX_POOL_SIZE = 10
    settings.MONGODB_MIN_POOL_SIZE = 11

    with pytest.raises(ValueError, match="cannot exceed"):
        settings.validate()