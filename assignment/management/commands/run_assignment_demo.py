import threading
import time

from django.core.management.base import BaseCommand
from django.db import transaction

from assignment import signals
from assignment.models import AuditLog, Order
from assignment.rectangle import Rectangle


class Command(BaseCommand):
    help = "Run live proofs for Q1, Q2, Q3 and the Rectangle class."

    def handle(self, *args, **options):
        self.stdout.write("=== Q1: Synchronous by default ===")
        signals.events.clear()
        signals.events.append("caller_before_send")
        start = time.monotonic()
        signals.demo_signal.send(sender=self.__class__, sleep_seconds=0.5)
        elapsed = time.monotonic() - start
        signals.events.append("caller_after_send")
        for event in signals.events:
            self.stdout.write(f"  {event}")
        self.stdout.write(
            f"  send() took {elapsed:.2f}s (receiver slept 0.5s) -> "
            "caller waited, so execution is SYNCHRONOUS."
        )

        self.stdout.write("\n=== Q2: Same thread as caller ===")
        self.stdout.write(
            f"  caller_thread_id={threading.get_ident()} "
            f"caller_thread_name={threading.current_thread().name}"
        )
        self.stdout.write(
            "  (compare with receiver_thread_id/name printed above -> SAME thread)"
        )

        self.stdout.write("\n=== Q3: Same DB transaction as caller ===")
        Order.objects.all().delete()
        AuditLog.objects.all().delete()
        try:
            with transaction.atomic():
                Order.objects.create(name="demo order")
                signals.demo_signal.send(
                    sender=self.__class__, write_audit=True
                )
                self.stdout.write(
                    f"  inside transaction: orders={Order.objects.count()}, "
                    f"audit_logs={AuditLog.objects.count()}"
                )
                raise RuntimeError("force rollback")
        except RuntimeError:
            pass
        self.stdout.write(
            f"  after rollback: orders={Order.objects.count()}, "
            f"audit_logs={AuditLog.objects.count()} -> receiver write "
            "rolled back with caller, so SAME transaction."
        )

        self.stdout.write("\n=== Custom Classes: Rectangle ===")
        rect = Rectangle(10, 5)
        for item in rect:
            self.stdout.write(f"  {item}")
