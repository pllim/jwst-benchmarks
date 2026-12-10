import io
import os
import time


def test_control(resource_tracker, request):
    """
    This is a control.

    We keep this to see if any resource usage regression
    is real because this test should always produce similar
    benchmarks. If other tests show peakmem/runtime spikes,
    and this test also show similar spikes,
    then we can probably ignore the spikes.
    """
    with resource_tracker.track(log=request):
        # Spend some time
        time.sleep(0.1)
        # Use some memory
        buff = io.StringIO(
            os.linesep.join(["yeehaw"] * 1000)
        )
        buff.seek(0)
        buff.readlines()
