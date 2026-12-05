"""SLA первого ответа: срок считается в рабочих минутах магазина."""
from .hours import add_working_minutes

FIRST_RESPONSE_MINUTES = {"standard": 240, "premium": 60}


def first_response_deadline(ticket, shop):
    minutes = FIRST_RESPONSE_MINUTES[shop["plan"]]
    return add_working_minutes(ticket["created_at"], minutes, shop["utc_offset"])


def is_breached(ticket, shop, now):
    deadline = first_response_deadline(ticket, shop)
    answered = ticket.get("first_response_at")
    return (answered or now) > deadline
