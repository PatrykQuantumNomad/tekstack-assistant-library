#!/bin/bash

# Description: This script is used to build and publish python libs.
#              It runs stubgen, copies output, removes the dist directory,
#              builds the project with poetry, and publishes the project with twine.
#
# Author: Patryk Golabek
#
# Copyright: 2023 Translucent Computing Inc.

# Exit the script as soon as a command fails
set -e

# Set log file
LOG_FILE="build_and_publish.log"

# Function to log with date and time
function log_message {
    echo "$(date +"%Y-%m-%d %H:%M:%S") - $1" | tee -a $LOG_FILE
}

# Dependencies
dependencies=("poetry" "stubgen" "twine")

log_message "INFO: Checking dependencies..."
for dep in "${dependencies[@]}"
do
    if ! command -v $dep &> /dev/null
    then
        log_message "ERROR: $dep is required but it's not installed. Please install it and run the script again."
        exit
    fi
done

log_message "INFO: All dependencies are installed."

# Variables
OUT_DIR=${OUT_DIR:-out}
SRC_DIR=${SRC_DIR:-src}
DIST_DIR=${DIST_DIR:-dist}
REPO_URL=${REPO_URL:-https://northamerica-northeast1-python.pkg.dev/tcinc-dev/tekstack-python-repo/}

# User confirmation for removing dist directory
read -p "The script will remove the $DIST_DIR directory. Do you want to continue? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]
then
    log_message "INFO: Running stubgen..."
    poetry run stubgen -p tekstack_assistant -o $OUT_DIR/

    log_message "INFO: Copying stubgen output to $SRC_DIR/..."
    cp -rf $OUT_DIR/* $SRC_DIR/

    log_message "INFO: Removing old $DIST_DIR directory..."
    rm -rf $DIST_DIR

    log_message "INFO: Bumping version..."
    poetry version patch


    log_message "INFO: Building the project..."
    poetry build

    log_message "INFO: Publishing the project..."
    twine upload --repository-url $REPO_URL $DIST_DIR/*

    log_message "INFO: All steps completed successfully."
fi
