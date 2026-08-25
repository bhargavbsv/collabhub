"""Production settings and Celery beat configuration tests."""


def test_celery_beat_schedule_configured():
    from django.conf import settings

    assert "cleanup-old-notifications" in settings.CELERY_BEAT_SCHEDULE
    entry = settings.CELERY_BEAT_SCHEDULE["cleanup-old-notifications"]
    assert entry["task"] == "apps.notifications.tasks.cleanup_old_notifications"
