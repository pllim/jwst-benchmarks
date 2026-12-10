def test_must_fail(resource_tracker, request):
    """
    This is destined to fail.

    We can keep this as a control to see if any
    resource usage regression is real because
    this test will always produce similar benchmarks.
    If other tests show peakmem/runtime spikes,
    and this test also show similar spikes,
    then we can probably ignore the spikes.

    Maybe it does not have to fail to be a control
    but failing it gives us a plot with red markers
    instead of green, making it obvious that the
    plot is "special."
    """
    with resource_tracker.track(log=request):
        raise ValueError("ooops")
