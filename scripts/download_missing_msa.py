import glob
import os
from argparse import ArgumentParser
from pathlib import Path

import stdatamodels.jwst.datamodels as dm

__all__ = ["find_and_download"]


def find_and_download(datadir, dry_run=False):
    """
    Find and optionally download any missing MSAMETFL files.

    For NIRSpec MSA spec2 calibration, they are needed but
    stored separately.

    .. note:: This function requires astroquery for download.

    Parameters
    ----------
    datadir : str
        Directory containing rate files to check.
        Any missing MSAMETFL files will also be saved here.

    dry_run : bool
        Do not actually download the missing files.

    Returns
    -------
    file_list : list of str
        Missing MSAMETFL files, which are downloaded if not
        a dry run, for auditing purpose.
    """
    if not dry_run:
        try:
            from astroquery.mast import MastMissions
        except ImportError:
            raise ImportError("Install astroquery to run this function") from None

    file_list = []
    datapath = Path(datadir)

    for rate_file in glob.iglob(os.path.join(datadir, "*_rate.fits")):
        with dm.open(rate_file) as model:
            msa = model.meta.instrument.msa_metadata_file
            if not msa:
                continue
            if not (datapath / msa).exists():
                file_list.append(msa)

    if not dry_run and file_list:
        m = MastMissions()
        m.mission = "JWST"
        for fname in file_list:
            m.download_file(fname, local_path=datadir, verbose=False)

    return file_list


if __name__ == "__main__":
    parser = ArgumentParser(
        description="Find and download missing any MSAMETFL file for all rate files in the given data directory."
    )
    parser.add_argument(
        "datadir", help="Directory containing rate files to check. Any missing MSAMETFL files will also be saved here."
    )
    parser.add_argument("--dry-run", action="store_true", help="Report missing MSAMETFL files but do not download.")
    parser.add_argument(
        "--version",
        action="version",
        version="0.1",
        help="Print package version and exit.",
    )

    args = parser.parse_args()
    datadir = args.datadir
    dry_run = args.dry_run
    file_list = find_and_download(datadir, dry_run=dry_run)
    if dry_run:
        print("The following files are missing (no download):")
    else:
        print(f"The following files are missing and downloaded to {datadir}:")
    for fname in file_list:
        print(f"  {fname}")
