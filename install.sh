#!/bin/bash
################################################################################
# Music Box Installation Script
# For Raspberry Pi 4 with Sense HAT
################################################################################

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Installation directory
INSTALL_DIR="/home/pi/musicbox"
MUSIC_MOUNT="/mnt/synology_music"

echo -e "${BLUE}================================${NC}"
echo -e "${BLUE}Music Box Installation Script${NC}"
echo -e "${BLUE}================================${NC}"
echo

# Check if running as pi user
if [ "$USER" != "pi" ]; then
    echo -e "${YELLOW}Warning: This script should be run as the 'pi' user${NC}"
    echo -e "${YELLOW}Continuing anyway...${NC}"
    echo
fi

# Update system
echo -e "${GREEN}[1/9] Updating system packages...${NC}"
sudo apt-get update
echo

# Install required packages
echo -e "${GREEN}[2/9] Installing required packages...${NC}"
sudo apt-get install -y \
    python3 \
    python3-pip \
    python3-sense-hat \
    mpd \
    mpc \
    cifs-utils \
    bluetooth \
    bluez \
    pulseaudio \
    pulseaudio-module-bluetooth \
    python3-mpd2
echo

# Install Python packages
echo -e "${GREEN}[3/9] Installing Python packages...${NC}"
sudo pip3 install --upgrade pip
sudo pip3 install sense-hat python-mpd2
echo

# Configure PulseAudio for Bluetooth
echo -e "${GREEN}[4/9] Configuring PulseAudio...${NC}"
if ! grep -q "load-module module-switch-on-connect" /etc/pulse/default.pa; then
    echo "load-module module-switch-on-connect" | sudo tee -a /etc/pulse/default.pa
fi
echo

# Configure MPD
echo -e "${GREEN}[5/9] Configuring MPD...${NC}"
sudo systemctl stop mpd

# Backup original MPD config
if [ -f /etc/mpd.conf ] && [ ! -f /etc/mpd.conf.backup ]; then
    sudo cp /etc/mpd.conf /etc/mpd.conf.backup
fi

# Create MPD configuration
sudo tee /etc/mpd.conf > /dev/null <<EOF
# Music directory
music_directory     "$MUSIC_MOUNT"

# Playlists directory
playlist_directory  "/var/lib/mpd/playlists"

# Database file
db_file             "/var/lib/mpd/tag_cache"

# Log file
log_file            "/var/log/mpd/mpd.log"

# PID file
pid_file            "/run/mpd/pid"

# State file
state_file          "/var/lib/mpd/state"

# Sticker database
sticker_file        "/var/lib/mpd/sticker.sql"

# Bind to all addresses
bind_to_address     "localhost"

# Port
port                "6600"

# Audio output for PulseAudio
audio_output {
    type        "pulse"
    name        "PulseAudio"
}

# Optional: ALSA output (fallback)
audio_output {
    type        "alsa"
    name        "ALSA"
    device      "hw:0,0"
    mixer_type  "software"
}
EOF

# Set proper permissions for MPD
sudo chown -R mpd:audio /var/lib/mpd
sudo chown -R mpd:audio /var/log/mpd
echo

# Create installation directory
echo -e "${GREEN}[6/9] Creating installation directory...${NC}"
sudo mkdir -p "$INSTALL_DIR"
sudo chown pi:pi "$INSTALL_DIR"

# Copy files
if [ -f "sense_hat_driver.py" ]; then
    cp sense_hat_driver.py "$INSTALL_DIR/"
    cp musicbox.py "$INSTALL_DIR/"
    cp config.ini "$INSTALL_DIR/"
    chmod +x "$INSTALL_DIR/sense_hat_driver.py"
    chmod +x "$INSTALL_DIR/musicbox.py"
    echo -e "${GREEN}✓ Files copied to $INSTALL_DIR${NC}"
else
    echo -e "${RED}Error: Source files not found in current directory${NC}"
    exit 1
fi
echo

# Create mount point
echo -e "${GREEN}[7/9] Creating mount point for Synology...${NC}"
sudo mkdir -p "$MUSIC_MOUNT"
sudo chown pi:pi "$MUSIC_MOUNT"
echo

# Configure systemd service
echo -e "${GREEN}[8/9] Installing systemd service...${NC}"
sudo cp musicbox.service /etc/systemd/system/
sudo systemctl daemon-reload
echo

# Enable services
echo -e "${GREEN}[9/9] Enabling services...${NC}"
sudo systemctl enable mpd
sudo systemctl enable bluetooth
sudo systemctl start mpd
sudo systemctl start bluetooth

# Don't enable musicbox service yet - let user configure first
echo -e "${YELLOW}Note: Music Box service not enabled yet${NC}"
echo -e "${YELLOW}Configure config.ini first, then run:${NC}"
echo -e "${YELLOW}  sudo systemctl enable musicbox${NC}"
echo -e "${YELLOW}  sudo systemctl start musicbox${NC}"
echo

# Create log directory
sudo mkdir -p /var/log
sudo touch /var/log/musicbox.log
sudo chown pi:pi /var/log/musicbox.log

echo
echo -e "${BLUE}================================${NC}"
echo -e "${GREEN}Installation Complete!${NC}"
echo -e "${BLUE}================================${NC}"
echo
echo -e "${YELLOW}Next Steps:${NC}"
echo -e "1. Edit the configuration file:"
echo -e "   ${BLUE}nano $INSTALL_DIR/config.ini${NC}"
echo
echo -e "2. Update these settings:"
echo -e "   - Synology host IP address"
echo -e "   - Synology share name"
echo -e "   - Bluetooth device name (your JBL headphones)"
echo -e "   - Bluetooth device MAC (use: bluetoothctl devices)"
echo
echo -e "3. Test the Sense HAT driver:"
echo -e "   ${BLUE}cd $INSTALL_DIR${NC}"
echo -e "   ${BLUE}python3 sense_hat_driver.py${NC}"
echo
echo -e "4. Pair your Bluetooth device:"
echo -e "   ${BLUE}bluetoothctl${NC}"
echo -e "   In bluetoothctl:"
echo -e "   - power on"
echo -e "   - agent on"
echo -e "   - scan on"
echo -e "   - pair <MAC_ADDRESS>"
echo -e "   - trust <MAC_ADDRESS>"
echo -e "   - connect <MAC_ADDRESS>"
echo
echo -e "5. Test the Music Box manually:"
echo -e "   ${BLUE}cd $INSTALL_DIR${NC}"
echo -e "   ${BLUE}python3 musicbox.py${NC}"
echo
echo -e "6. Enable auto-start on boot:"
echo -e "   ${BLUE}sudo systemctl enable musicbox${NC}"
echo -e "   ${BLUE}sudo systemctl start musicbox${NC}"
echo
echo -e "${GREEN}Enjoy your Music Box!${NC}"
echo
