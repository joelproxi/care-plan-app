import uuid

from django.db import models
from django.db.models import BooleanField, DateTimeField, UUIDField


class BaseModel(models.Model):
    objects = models.Manager()

    class DoesNotExist(Exception):
        pass

    id: UUIDField = UUIDField(primary_key=True, default=uuid.uuid7, editable=False)
    created_at: DateTimeField = DateTimeField(auto_now_add=True)
    updated_at: DateTimeField = DateTimeField(auto_now=True)
    is_active: BooleanField = BooleanField(default=True)

    class Meta:
        abstract = True
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["-created_at"], name="idx_base_created_at"),
            models.Index(fields=["is_active"], name="idx_base_is_active"),
        ]
