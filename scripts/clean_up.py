import glob
import os
import shutil
import time
import warnings

__all__ = ["rm_old_dirs"]


def rm_old_dirs(root, prefix="run_", max_life=90, verbose=True):
    """
    Delete all directories starting with ``prefix`` in ``root``
    older than ``max_life`` days.

    .. note:: This can take a while if directories are huge.

    Parameters
    ----------
    root : str
        Root directory containing directories to delete.

    prefix : str
        Only directory names starting with this string
        are checked.

    max_life : float
        Maximum allowed life span in days. Naively
        assumes there are 86400 seconds in a day.

    verbose : bool
        Extra log info.
    """
    max_sec = 86400.0 * max_life
    t_now = time.time()  # sec

    for d in glob.iglob(os.path.join(root, prefix + "*")):
        if not os.path.isdir(d):
            continue

        if (t_now - os.stat(d).st_mtime) < max_sec:
            if verbose:
                print(f"{d} is newer than {max_life} day(s) -- skipped")
            continue

        try:
            shutil.rmtree(d)
        except Exception as e:  # noqa: BLE001
            warnings.warn(f"{d} cannot be deleted -- {e!r}", UserWarning)
        else:
            if verbose:
                print(f"{d} successfully deleted")


if __name__ == "__main__":
    """CLI for cron job."""
    rm_old_dirs(os.environ["BENCHROOT"])
