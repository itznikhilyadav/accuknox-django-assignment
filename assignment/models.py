from django.db import models


class Order(models.Model):
    """Caller-side model used for the transaction proof (Q3)."""

    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class AuditLog(models.Model):
    """Written by the signal receiver; used to prove Q3 rollback."""

    message = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.message
