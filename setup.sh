#!/bin/bash

# Source OS detection
# shellcheck disable=1091
source ./installer/lib/detect-os.sh

# shared.sh runs as a child process and branches on the platform
export PLATFORM

# Reject unsupported hosts before shared setup can install anything.
if [[ $PLATFORM != "darwin" && $PLATFORM != "omarchy" ]]; then
  echo "ERROR: Unsupported platform detected: $OS"
  echo "This installer supports macOS and Omarchy only"
  exit 1
fi

# Run shared installation steps
echo 'Installing shared steps...'
./installer/lib/shared.sh

# Run platform-specific installation
case "$PLATFORM" in
  darwin)
    echo 'macOS detected'
    ./installer/platforms/darwin.sh
    ;;
  omarchy)
    echo 'Omarchy detected, getting required packages...'
    ./installer/platforms/omarchy.sh
    ;;
esac

task install "$@"
