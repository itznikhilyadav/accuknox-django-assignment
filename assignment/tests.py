import threading
import time

from django.db import transaction
from django.test import TestCase, TransactionTestCase

from . import signals
from .models import AuditLog, Order
from .rectangle import Rectangle


class Q1SynchronousTests(TestCase):
    """Q1: Django signals are synchronous by default."""

    def setUp(self):
        signals.events.clear()

    def test_receiver_runs_before_send_returns(self):
        signals.events.append("caller_before_send")
        signals.demo_signal.send(sender=self.__class__)
        signals.events.append("caller_after_send")

        # The receiver finished *before* the caller continued.
        self.assertEqual(signals.events[0], "caller_before_send")
        self.assertIn("receiver_finished", signals.events)
        self.assertLess(
            signals.events.index("receiver_finished"),
            signals.events.index("caller_after_send"),
        )

    def test_caller_waits_for_slow_receiver(self):
        start = time.monotonic()
        signals.demo_signal.send(sender=self.__class__, sleep_seconds=0.2)
        elapsed = time.monotonic() - start
        # If it were asynchronous, send() would return almost instantly.
        self.assertGreaterEqual(elapsed, 0.2)


class Q2SameThreadTests(TestCase):
    """Q2: By default, receivers run in the same thread as the caller."""

    def setUp(self):
        signals.events.clear()

    def test_receiver_thread_matches_caller_thread(self):
        caller_id = threading.get_ident()
        caller_name = threading.current_thread().name
        signals.demo_signal.send(sender=self.__class__)

        thread_event = next(
            e for e in signals.events if e.startswith("receiver_thread_id=")
        )
        self.assertIn(f"receiver_thread_id={caller_id}", thread_event)
        self.assertIn(f"receiver_thread_name={caller_name}", thread_event)


class Q3SameTransactionTests(TransactionTestCase):
    """
    Q3: By default, receivers run in the same database transaction as
    the caller. TransactionTestCase is used (not TestCase) because
    TestCase wraps everything in a transaction that never commits, which
    would hide real commit/rollback behaviour.
    """

    def setUp(self):
        signals.events.clear()

    def test_receiver_write_rolls_back_with_caller(self):
        with self.assertRaises(RuntimeError):
            with transaction.atomic():
                Order.objects.create(name="caller order")
                # Receiver writes an AuditLog row inside this transaction.
                signals.demo_signal.send(
                    sender=self.__class__, write_audit=True
                )
                self.assertEqual(AuditLog.objects.count(), 1)
                raise RuntimeError("force rollback")

        # Both the caller's row AND the receiver's row are gone:
        # they were in the same transaction.
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(AuditLog.objects.count(), 0)

    def test_receiver_write_commits_with_caller(self):
        with transaction.atomic():
            Order.objects.create(name="caller order")
            signals.demo_signal.send(sender=self.__class__, write_audit=True)

        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(AuditLog.objects.count(), 1)

    def test_on_commit_runs_only_after_commit(self):
        """
        Related distinction: transaction.on_commit() callbacks are the
        exception -- Django deliberately defers them until after commit,
        unlike ordinary signal receivers.
        """
        fired = []
        with transaction.atomic():
            transaction.on_commit(lambda: fired.append("committed"))
            self.assertEqual(fired, [])  # not yet: still inside atomic
        self.assertEqual(fired, ["committed"])


class RectangleTests(TestCase):
    def test_iteration_order_and_values(self):
        rect = Rectangle(10, 5)
        self.assertEqual(list(rect), [{"length": 10}, {"width": 5}])

    def test_can_iterate_twice(self):
        rect = Rectangle(3, 4)
        self.assertEqual(list(rect), [{"length": 3}, {"width": 4}])
        self.assertEqual(list(rect), [{"length": 3}, {"width": 4}])

    def test_attributes(self):
        rect = Rectangle(7, 2)
        self.assertEqual(rect.length, 7)
        self.assertEqual(rect.width, 2)
