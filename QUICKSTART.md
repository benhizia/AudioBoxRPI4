# Quick Start Guide

Get your Music Box up and running in 5 steps!

## Prerequisites

- Raspberry Pi 4 with Raspbian OS installed
- Sense HAT attached
- Connected to network (Wi-Fi or Ethernet)
- Bluetooth headphones powered on

## Installation Steps

### 1. Download and Install

```bash
cd ~
# If you have git:
git clone <repository-url> musicbox
cd musicbox

# Run installation:
./install.sh
```

The installation takes about 5-10 minutes depending on your internet speed.

### 2. Configure Your Settings

```bash
nano /home/pi/musicbox/config.ini
```

**Minimum required changes:**

```ini
[Synology]
host = 192.168.1.XXX          # Your NAS IP

[Bluetooth]
device_name = JBL             # Your headphones name
```

Save with `Ctrl+O`, exit with `Ctrl+X`.

### 3. Pair Bluetooth Headphones

```bash
bluetoothctl
```

In bluetoothctl:
```
power on
agent on
scan on
# Wait for your device to appear
pair XX:XX:XX:XX:XX:XX
trust XX:XX:XX:XX:XX:XX
quit
```

### 4. Test It!

```bash
cd /home/pi/musicbox
python3 musicbox.py
```

Watch the LED matrix for status messages. Press the joystick to start browsing music!

### 5. Enable Auto-Start

Once it works:

```bash
sudo systemctl enable musicbox
sudo systemctl start musicbox
```

Done! Your Music Box will now start automatically on boot.

## Quick Reference

### Management Commands

Use the management script for easy control:

```bash
cd /home/pi/musicbox
./manage.sh
```

### Manual Commands

```bash
# Start/Stop/Restart
sudo systemctl start musicbox
sudo systemctl stop musicbox
sudo systemctl restart musicbox

# View status
sudo systemctl status musicbox

# View logs
sudo journalctl -u musicbox -f
tail -f /var/log/musicbox.log

# Test Sense HAT
python3 /home/pi/musicbox/sense_hat_driver.py
```

### Joystick Controls

**Browsing:**
- UP/DOWN: Navigate folders
- MIDDLE: Select folder
- LEFT: Go back

**Playing:**
- MIDDLE: Play/Pause
- UP: Previous track
- DOWN/RIGHT: Next track
- LEFT: Stop and browse

### LED Colors

- Yellow: Booting
- Blue: Searching Bluetooth
- Green: Ready/Playing
- Red: Error
- Cyan: Browsing

## Troubleshooting

### "BT Not Found"

1. Make sure headphones are on and in pairing mode
2. Check if already paired: `bluetoothctl devices`
3. Try connecting manually: `bluetoothctl connect XX:XX:XX:XX:XX:XX`

### "NAS Mount Fail"

1. Verify IP address: `ping 192.168.1.XXX`
2. Check share name in Synology DSM
3. Try manual mount:
   ```bash
   sudo mount -t cifs //192.168.1.XXX/music /mnt/synology_music -o guest
   ```

### No Music Found

1. Update MPD database:
   ```bash
   mpc update
   mpc ls
   ```

2. Check mount point:
   ```bash
   ls /mnt/synology_music
   ```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Customize LED colors and icons in `sense_hat_driver.py`
- Adjust scroll speed in `config.ini`
- Set up auto-mount in `/etc/fstab` for faster boot

## Getting Help

Check the logs for errors:
```bash
tail -f /var/log/musicbox.log
sudo journalctl -u musicbox -f
```

## Enjoy!

Your headless Music Box is ready to rock! 🎵
