"""Like ResourceTracker from ci-watson but can be named.

.. code-block:: python

    def test_long_step(named_tracker, request):
        with named_tracker.track(log=request):  # name="default"
            # something that takes memory and time
            pass

        with named_tracker.track(log=request, name="thing1"):
            # something that takes memory and time
            pass

        with named_tracker.track(log=request, name="thing2"):
            # something that takes memory and time
            pass

"""
import time
import tracemalloc
from contextlib import ExitStack, contextmanager

import pytest

__all__ = []


class _TrackRuntime:
    """Runtime tracker context."""

    def __enter__(self):
        self._t0 = time.monotonic()

    def __exit__(self, exc_type, exc_value, traceback):
        self.value = time.monotonic() - self._t0

    def log(self):
        return ("tracked-time", self.value)


class _TrackPeakMemory:
    """Peak memory tracker context."""

    def __enter__(self):
        tracemalloc.start()

    def __exit__(self, exc_type, exc_value, traceback):
        _, self.value = tracemalloc.get_traced_memory()
        tracemalloc.stop()

    def log(self):
        return ("tracked-peakmem", self.value)


class NamedTracker:
    """Track resources used during track context."""

    def __init__(self):
        self._trackers = [_TrackPeakMemory(), _TrackRuntime()]

    def log(self, request, name="default"):
        """Log tracked resource usage to the pytest request user properties.

        Parameters
        ----------
        request : pytest.FixtureRequest
            Must be a function-scoped pytest request fixture result.
        """
        request.node.user_properties.append(("tracked-name", name))
        request.node.user_properties.extend(t.log() for t in self._trackers)

    @contextmanager
    def track(self, log=None, name="default"):
        """Context during which resources are tracked.

        Parameters
        ----------
        log : pytest.FixtureRequest, optional
            If provided, log the usage to the provided request fixture result.
        """
        try:
            with ExitStack() as stack:
                [stack.enter_context(t) for t in self._trackers]
                yield self
        finally:
            if log:
                self.log(log, name=name)


@pytest.fixture(scope="module")
def named_tracker():
    return NamedTracker()
