from .models import Notification


def notify(recipient, type, title, message, link=''):
    """Create a notification for a user."""
    Notification.objects.create(
        recipient=recipient,
        type=type,
        title=title,
        message=message,
        link=link,
    )


def notify_many(recipients, type, title, message, link=''):
    """Create the same notification for multiple users."""
    for user in recipients:
        notify(user, type, title, message, link)
