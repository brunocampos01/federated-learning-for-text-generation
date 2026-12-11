#!/usr/bin/env bash
# Author: brunocampos01
# ----------------------------------- #
set -euo pipefail

# The original Gutenberg URL (www.gutenberg.org/files/100/old/1994-01-100.zip)
# now returns 404, so the default is the Internet Archive copy of that file.
DEFAULT_URL='https://web.archive.org/web/2019id_/http://www.gutenberg.org/files/100/old/1994-01-100.zip'
URL="${DEFAULT_URL}"
PATH_TO_SAVE=''

usage() {
cat << EOF
Download and unzip the Shakespeare dataset

Usage:
    ${0} -p "<path_to_save>" [-u "<url>"]
EOF
}

while getopts u:p:h OPT
do
    case "${OPT}" in
        u)
            URL="${OPTARG}"
            ;;
        p)
            PATH_TO_SAVE="${OPTARG}"
            ;;
        *)
            usage
            exit 1
            ;;
   esac
done

if [ -z "${URL}" ] || [ -z "${PATH_TO_SAVE}" ]; then
    echo "Missing url=${URL} or path_to_save=${PATH_TO_SAVE}" >&2
    usage
    exit 1
fi

mkdir -p "${PATH_TO_SAVE}"
ZIP_FILE="${PATH_TO_SAVE}/temp_file.zip"
trap 'rm -f "${ZIP_FILE}"' EXIT

echo "----------- Downloading data -----------"
curl --fail --location --silent --show-error --output "${ZIP_FILE}" "${URL}"

echo "--------------- Unzip ------------------"
if command -v unzip > /dev/null; then
    unzip -o "${ZIP_FILE}" -d "${PATH_TO_SAVE}"
else
    python -c 'import sys, zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])' \
        "${ZIP_FILE}" "${PATH_TO_SAVE}"
fi
