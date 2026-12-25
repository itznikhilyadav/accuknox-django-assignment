# AccuKnox Django Trainee Assignment

**Candidate:** Nikhil Yadav
**Topics:** Django Signals + Custom Classes

This is a complete Django project (not standalone Python files). Every answer
below is proved by runnable code: automated tests in `assignment/tests.py`
and a live demo management command.

## How to run

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py test                     # 9 automated tests
python manage.py run_assignment_demo      # live proof output for Q1-Q3 + Rectangle
python manage.py runserver                # optional: open http://127.0.0.1:8000/
```

Project layout:

```
config/                 Django project settings/urls
assignment/
  models.py             Order (caller) + AuditLog (written by receiver)
  signals.py            Custom signal `demo_signal` + receiver
  rectangle.py          Rectangle custom class
  tests.py              Tests proving Q1, Q2, Q3 and Rectangle
  management/commands/run_assignment_demo.py
```

---

## Topic: Django Signals

### Q1. Are Django signals executed synchronously or asynchronously by default?

**Answer: Synchronously.**

When a signal is sent with `signal.send(...)`, Django calls each connected
receiver function directly, one after another, in the normal flow of
execution. `send()` returns only after every receiver has finished. Django
does not spawn a thread, queue, or background task for signals by default
(for async work you would explicitly use something like Celery, or
`transaction.on_commit()` to defer a callback).

**Proof in this project** (`assignment/signals.py`, `assignment/tests.py` —
`Q1SynchronousTests`):

1. Ordering: the caller appends `caller_before_send`, sends the signal, then
   appends `caller_after_send`. The shared `events` log shows
   `receiver_started` / `receiver_finished` **between** the two caller
   entries — the receiver ran before the caller continued.
2. Waiting: the receiver sleeps for 0.2s in the test (0.5s in the demo
   command). `send()` takes at least that long to return, proving the caller
   waits for the receiver. If signals were asynchronous, `send()` would
   return almost instantly.

Demo output:

```
=== Q1: Synchronous by default ===
  caller_before_send
  receiver_started
  receiver_thread_id=... receiver_thread_name=MainThread
  receiver_finished
  caller_after_send
  send() took 0.50s (receiver slept 0.5s) -> caller waited, so execution is SYNCHRONOUS.
```

### Q2. Do Django signals run in the same thread as the caller?

**Answer: Yes, by default.**

Because receivers are ordinary function calls made by `send()`, they execute
in whatever thread sent the signal. Django does not create a new thread for
signal dispatch.

**Proof in this project** (`Q2SameThreadTests`): the receiver records
`threading.get_ident()` and `threading.current_thread().name`; the test
asserts both exactly match the caller's thread id and name. The demo command
prints both so they can be compared visually — they are identical
(`MainThread`, same id).

### Q3. By default, do Django signals run in the same database transaction as the caller?

**Answer: Yes, by default.**

A receiver is just Python code running in the caller's thread and database
connection, so any ORM writes it makes participate in the caller's current
transaction (`transaction.atomic()` block, or autocommit if there is none).
If the caller's transaction rolls back, the receiver's writes roll back too;
if it commits, they commit together.

**Proof in this project** (`Q3SameTransactionTests`, using
`TransactionTestCase` so real commit/rollback is observed — `TestCase` would
wrap everything in a never-committed transaction and hide this):

1. Rollback: inside `transaction.atomic()`, the caller creates an `Order`,
   sends the signal, and the receiver creates an `AuditLog` row. Raising an
   exception rolls the transaction back — afterwards **both** `Order` and
   `AuditLog` counts are 0.
2. Commit: the same flow without an exception leaves both rows present
   (counts are 1 and 1).

Demo output:

```
=== Q3: Same DB transaction as caller ===
  inside transaction: orders=1, audit_logs=1
  after rollback: orders=0, audit_logs=0 -> receiver write rolled back with caller, so SAME transaction.
```

**Related distinction:** `transaction.on_commit(callback)` is the deliberate
exception — Django defers those callbacks until after the transaction
successfully commits (and discards them on rollback). That is often the right
tool when a signal receiver must trigger external side effects (emails, API
calls) only for committed data. A test for this is included
(`test_on_commit_runs_only_after_commit`). Ordinary signal receivers
themselves are **not** deferred this way.

---

## Topic: Custom Classes — Rectangle

`assignment/rectangle.py`:

```python
class Rectangle:
    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        yield {"length": self.length}
        yield {"width": self.width}
```

- `__init__` takes `length: int` and `width: int`.
- `__iter__` makes instances iterable. It yields `{'length': <value>}` first,
  then `{'width': <value>}`.
- Because `__iter__` is a generator function, each `iter()` call creates a
  fresh iterator, so the same `Rectangle` can be iterated repeatedly.

```python
>>> rect = Rectangle(10, 5)
>>> list(rect)
[{'length': 10}, {'width': 5}]
>>> for item in rect:
...     print(item)
{'length': 10}
{'width': 5}
```

Covered by `RectangleTests` in `assignment/tests.py`.

---

## Test results

```
Ran 9 tests in 0.249s
OK
```

- Q1: 2 tests (ordering + caller waits for slow receiver)
- Q2: 1 test (thread id/name match)
- Q3: 3 tests (rollback, commit, on_commit distinction)
- Rectangle: 3 tests (iteration order/values, re-iteration, attributes)
