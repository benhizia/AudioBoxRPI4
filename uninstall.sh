#!/bin/bash
################################################################################
# Music Box Uninstallation Script
################################################################################

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}Music Box Uninstallation${NC}"
echo -e "${YELLOW}========================${NC}"
echo
echo -e "${RED}This will remove the Music Box service and files.${NC}"
echo -e "${RED}MPD, Bluetooth, and system packages will remain installed.${NC}"
echo
read -p "Are you sure you want to uninstall? (y/N) " -n 1 -r
echo

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${GREEN}Uninstallation cancelled.${NC}"
    exit 0
fi

echo
echo -e "${YELLOW}Stopping and disabling service...${NC}"
sudo systemctl stop musicbox 2>/dev/null || true
sudo systemctl disable musicbox 2>/dev/null || true

echo -e "${YELLOW}Removing service file...${NC}"
sudo rm -f /etc/systemd/system/musicbox.service
sudo systemctl daemon-reload

echo -e "${YELLOW}Removing installation directory...${NC}"
read -p "Remove /home/pi/musicbox? (y/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    rm -rf /home/pi/musicbox
    echo -e "${GREEN}✓ Installation directory removed${NC}"
fi

echo -e "${YELLOW}Removing log file...${NC}"
sudo rm -f /var/log/musicbox.log

echo -e "${YELLOW}Unmounting Synology share...${NC}"
sudo umount /mnt/synology_music 2>/dev/null || true

echo
echo -e "${GREEN}Uninstallation complete!${NC}"
echo
echo -e "${YELLOW}Note: System packages (MPD, Bluetooth, etc.) were not removed.${NC}"
echo -e "${YELLOW}To remove them manually:${NC}"
echo -e "  sudo apt-get remove mpd mpc bluetooth bluez pulseaudio-module-bluetooth"
echo
