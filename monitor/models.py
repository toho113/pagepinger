import uuid
from django.db import models

class Query(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    url = models.URLField(max_length=2000)
    regex = models.CharField(max_length=200)
    interval = models.PositiveIntegerField(default=60, help_text="Check frequency in seconds")
    is_active = models.BooleanField(default=True)
    use_selenium = models.BooleanField(default=False, help_text="Use Selenium to render JavaScript")
    last_checked = models.DateTimeField(null=True, blank=True)
    last_result = models.BooleanField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.url} ({'Active' if self.is_active else 'Inactive'})"

class NotificationSetting(models.Model):
    METHOD_CHOICES = [
        ('EMAIL', 'Email'),
        ('WEBHOOK', 'Webhook'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    query = models.ForeignKey(Query, on_delete=models.CASCADE, related_name='notification_settings')
    method = models.CharField(max_length=10, choices=METHOD_CHOICES)
    target = models.CharField(max_length=2000, help_text="Email address or webhook URL")
    is_enabled = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.get_method_display()} to {self.target}"