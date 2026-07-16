from app.config import Settings

def test_settings_defaults():
    settings = Settings()
    # Check default values
    assert settings.PORT == 8000
    assert settings.HOST == "0.0.0.0"
    assert settings.LOG_LEVEL == "INFO"
    assert settings.DATA_DIR == "/app/data"

