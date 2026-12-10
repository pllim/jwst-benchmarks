import os
from argparse import ArgumentParser

from resource_tracker_utils import write_html_per_dir

__all__ = []


def main():
    parser = ArgumentParser(description="Generate benchmarks reporting for given directories. See API documentation for resource_tracker_utils.write_html_per_dir() for more details.")
    parser.add_argument(
        "csvdir",
        help="Directory containing CSV files with benchmarks.",
    )
    parser.add_argument(
        "pngdir",
        help="Directory containing corresponding PNG plots.",
    )
    parser.add_argument(
        "htmldir",
        help="Directory for output HTML and PNG files."
    )
    parser.add_argument(
        "--version",
        action="version",
        version="0.1",
        help="Print package version and exit.",
    )

    args = parser.parse_args()
    csvdir = args.csvdir
    pngdir = args.pngdir
    htmldir = args.htmldir
    file_list = write_html_per_dir(csvdir, pngdir, htmldir)
    print(
        f"Ingested CSV from {csvdir}\n"
        f"Copied PNG from {pngdir}\n"
        f"Files written/copied to {htmldir}:"
    )
    for fname in file_list:
        print(f"  {os.path.relpath(fname, start=htmldir)}")


if __name__ == "__main__":
    main()
