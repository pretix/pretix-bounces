from pretix.base.models import LogEntry
from pretix.base.notifications import NotificationType, Notification
from django.utils.translation import gettext_lazy as _

from pretix.helpers.urls import mainreverse_absolute


class OrderEmailBounceNotificationType(NotificationType):
    required_permission = "event.orders:read"
    is_event_level = True
    action_type = "pretix_bounces.order.email.received"
    verbose_name = _("Order related E-Mail bounced")

    def __init__(self, event):
        super().__init__(event)

    def build_notification(self, logentry: LogEntry):
        d = logentry.parsed_data
        order = logentry.content_object

        n = Notification(
            event=None,
            organizer=logentry.organizer,
            title=_("Order related E-Mail bounced"),
            url=mainreverse_absolute(
                'control:event.order',
                kwargs={
                    'organizer': logentry.organizer.slug,
                    'event': logentry.event.slug,
                    'code': order.code,
                }
            )
        )

        return n


class CustomerEmailBounceNotificationType(NotificationType):
    required_permission = "organizer.customers:read"
    is_event_level = False
    action_type = "pretix_bounces.customer.email.received"
    verbose_name = _("Customer related E-Mail bounced")

    def __init__(self, organizer):
        super().__init__(organizer)

    def build_notification(self, logentry: LogEntry):
        d = logentry.parsed_data
        customer = logentry.content_object

        n = Notification(
            event=None,
            organizer=logentry.organizer,
            title=_("Customer related E-Mail bounced"),
            url=mainreverse_absolute(
                'control:organizer.customer',
                kwargs={
                    'organizer': logentry.organizer.slug,
                    'customer': customer.identifier,
                }
            )
        )

        return n

# We do not ship a UserEmailBounceNotificationType/pretix_bounces.user.email.received
# since this would be a notification that is tied to Site Admin Permissions
#
# Also, Notifications are sent with a user set - so if they bounced, they might create
# a mail loop of bounce notifications for the bounce itself.