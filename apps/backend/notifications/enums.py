from enum import Enum


class NotificationChannel(str, Enum):
    SMS = "SMS"
    WHATSAPP = "WHATSAPP"
    PUSH = "PUSH"

    @classmethod
    def choices(cls):
        return [(key.value, key.name) for key in cls]


class NotificationStatus(str, Enum):
    PENDING = "PENDING"
    SENT = "SENT"
    FAILED = "FAILED"

    @classmethod
    def choices(cls):
        return [(key.value, key.name) for key in cls]
