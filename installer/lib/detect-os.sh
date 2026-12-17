#!/bin/bash

# DETECT OS
# Shamelessly copied from stackoverflow:
# https://stackoverflow.com/questions/394230/how-to-detect-the-os-from-a-bash-script
# =================================================================================
lowercase() {
  echo "$1" | sed "y/ABCDEFGHIJKLMNOPQRSTUVWXYZ/abcdefghijklmnopqrstuvwxyz/"
}

OS="$(lowercase "$(uname)")"
KERNEL="$(uname -r)"
MACH="$(uname -m)"

if [ "${OS}" = "darwin" ]; then
  OS='mac'
  PLATFORM="darwin"
elif [ "$OS" = "linux" ] && [ -d /usr/share/omarchy ]; then
  # Omarchy (Arch + Hyprland). Plain Arch is not supported.
  PLATFORM="omarchy"
else
  PLATFORM="unsupported"
fi

readonly PLATFORM

echo
echo "==========================================="
echo "OS: $OS"
echo "PLATFORM: $PLATFORM"
echo "KERNEL: $KERNEL"
echo "MACH: $MACH"
echo "==========================================="
echo
