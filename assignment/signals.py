"""
Custom signal + receiver used to answer Q1-Q3.

Q1 (synchronous?): the receiver appends to ``events`` and, when asked,
sleeps. Because the caller only continues after ``send()`` returns, the
event order proves the receiver ran *before* the caller continued.

Q2 (same thread?): the receiver records ``threading.get_ident()`` and the
thread name, which the caller compares with its own.

Q3 (same transaction?): the receiver writes an ``AuditLog`` row with the
normal ORM, so it participates in whatever transaction the caller is in.
"""
import threading
import time

from django.dispatch import Signal, receiver

from .models import AuditLog

# Custom signal sent by the demo command / tests.
demo_signal = Signal()

# Shared, ordered log of what happened, in the order it happened.
events = []


@receiver(demo_signal)
def demo_receiver(sender, sleep_seconds=0, write_audit=False, **kwargs):
    events.append("receiver_started")
    if sleep_seconds:
        # If signals were asynchronous, the caller would not wait for this.
        time.sleep(sleep_seconds)
    if write_audit:
        AuditLog.objects.create(message="created by signal receiver")
    events.append(
        f"receiver_thread_id={threading.get_ident()} "
        f"receiver_thread_name={threading.current_thread().name}"
    )
    events.append("receiver_finished")
    return "receiver done"
