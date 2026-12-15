import glob
import os
from pathlib import Path

import pytest

from jwst.associations import Association, AssociationPool
from jwst.associations.generator.generate_per_candidate import generate_per_candidate
from jwst.lib.basic_utils import disable_logging
from jwst.pipeline import Detector1Pipeline

# Mark all tests in this module
pytestmark = [pytest.mark.bigdata]

PID_ROOTPATH = Path(os.environ["TEST_PIDDATA"])


def _check_n_outputs(suffixes, n_expected):
    """
    Check that each of the suffixes exist in expected number.

    Files are assumed to be in working directory.

    Parameters
    ----------
    suffixes : list/tuple of str
        Suffix to check; e.g., "rate".

    n_expected : int
        Number of files per suffix that is expected to exist.

    Raises
    ------
    FileNotFoundError
        Number of files is unexpected.
    """
    for sfx in suffixes:
        file_list = sorted(glob.glob(f"*_{sfx}.fits"))
        n_sfx = len(file_list)
        if n_sfx != n_expected:
            raise FileNotFoundError(
                f"Expect {n_expected} {sfx} file(s) but found {n_sfx}: "
                f"{', '.join(file_list)}"
            )


def _asn_to_process(step_name):
    """
    Filter list of ASN JSON and only return those okay to process.

    ASN JSON and member FITS files are assumed to be
    in the same directory already.

    Parameters
    ----------
    step_name : str
        Name of pipeline step to process; e.g., "image2".

    Returns
    -------
    file_list : list of str
        List of ASN JSON files we can safely process for benchmarking.
        This means we have found all member FITS files.
    """
    asn_list = sorted(glob.glob(f"*_{step_name}_*_asn.json"))
    file_list = []
    for fname in asn_list:
        with open(fname) as f:
            asn = Association.load(f, validate=False)
        member_list = [
            Path(m["expname"])
            for prod in asn["products"]
            for m in prod["members"]
        ]
        if all(m.exists() for m in member_list):
            file_list.append(fname)

    return file_list


def test_pipeline(_jail, named_tracker, request):
    """Run end-to-end pipeline for a proposal."""
    pid = "jw01611"
    cids = ["o008"]
    datapath = PID_ROOTPATH / pid

    # Start with pool CSV. There can be only one.
    file_list = glob.glob(str(datapath / "*.csv"))

    if len(file_list) != 1:
        raise FileNotFoundError(f"{pid} is missing CSV pool file.")

    pool_csv = file_list[0]
    with named_tracker.track(log=request, name="asn_generate"), disable_logging():
        pool = AssociationPool.read(pool_csv)
        associations = generate_per_candidate(pool, None, candidate_ids=cids)
        for asn in associations:
            fname, serialized = asn.dump()
            with open(fname, "w") as f:
                f.write(serialized)

    # detector1: uncal -> rate, rateints
    # Data provider should have provided what were necessary.
    file_list = sorted(glob.glob(str(datapath / "*_uncal.fits")))
    n_uncal = len(file_list)

    if n_uncal < 1:
        raise FileNotFoundError("No uncal for detector1.")

    with named_tracker.track(log=request, name="detector1", ninputs=n_uncal), disable_logging():
        for uncal in file_list:
            _ = Detector1Pipeline.call(uncal, save_results=True)

    # We do not capture logs nor compare truths, so do some checksum here.
    _check_n_outputs(("rate", "rateints"), n_uncal)

    # Sometimes ASN JSON is generated for a mode that does not have
    # input files available. We skip benchmarking in this case.
    file_list = _asn_to_process("image2")
    n_inputs = len(file_list)
    if n_inputs >= 1:
        pass  # UNTIL HERE
    # TODO: Generalize by extracting mode from jw01611-o008_spec3_00002_asn.json format -- new func
