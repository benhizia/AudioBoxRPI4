# Raspberry Pi Music Box

A headless music player for Raspberry Pi 4 with Sense HAT, designed to stream music from a Synology NAS to Bluetooth headphones.

## Features

- **Headless Operation**: No HDMI monitor, keyboard, or mouse required
- **Sense HAT Control**: 8x8 LED matrix display and joystick for complete control
- **Bluetooth Audio**: Automatic connection to JBL (or other) Bluetooth headphones
- **Network Music**: Stream music from Synology NAS share
- **MPD Integration**: Reliable music playback using Music Player Daemon
- **Visual Feedback**: Color-coded LED states for different phases
- **Auto-start**: Boots directly into Music Box on power-up

## Hardware Requirements

- Raspberry Pi 4 (or 3B+)
- Sense HAT 1.0 (2015) with 8x8 LED matrix and joystick
- Bluetooth headphones (tested with JBL)
- Synology NAS with music files
- MicroSD card (16GB+ recommended)
- Power supply for Raspberry Pi

## Software Requirements

- Raspbian OS (Raspberry Pi OS)
- Python 3.7+
- MPD (Music Player Daemon)
- Bluetooth support (BlueZ)
- PulseAudio with Bluetooth module

## Installation

### 1. Prepare Raspberry Pi

Flash Raspbian OS to your SD card and boot your Raspberry Pi. Make sure it's connected to your network.

### 2. Clone or Download This Repository

```bash
cd ~
git clone <repository-url> musicbox
cd musicbox
```

Or download the files manually to a directory on your Pi.

### 3. Run Installation Script

```bash
chmod +x install.sh
./install.sh
```

This script will:
- Install all required packages
- Configure MPD for network music playback
- Set up PulseAudio for Bluetooth audio
- Install systemd service for auto-start
- Create necessary directories

### 4. Configure the System

Edit the configuration file:

```bash
nano /home/pi/musicbox/config.ini
```

**Important settings to update:**

```ini
[Synology]
host = 192.168.1.100          # Your Synology IP address
share_name = music            # Your music share name
username =                    # Leave empty for guest access
password =

[Bluetooth]
device_name = JBL             # Your Bluetooth device name
device_mac =                  # Optional: MAC address for faster connection

[MPD]
music_directory = /mnt/synology_music
```

### 5. Pair Bluetooth Device

```bash
bluetoothctl
```

In the bluetoothctl prompt:

```
power on
agent on
scan on
# Wait to see your device, note its MAC address
pair XX:XX:XX:XX:XX:XX
trust XX:XX:XX:XX:XX:XX
connect XX:XX:XX:XX:XX:XX
quit
```

Update the `device_mac` in `config.ini` with your device's MAC address.

### 6. Test the Installation

#### Test Sense HAT Driver:

```bash
cd /home/pi/musicbox
python3 sense_hat_driver.py
```

This will run the interactive test mode. Follow the on-screen prompts to test the LED matrix and joystick.

#### Test Music Box Manually:

```bash
python3 musicbox.py
```

This will start the Music Box application. You should see status messages on the LED matrix.

### 7. Enable Auto-Start

Once everything works correctly:

```bash
sudo systemctl enable musicbox
sudo systemctl start musicbox
```

The Music Box will now start automatically on boot!

## Usage

### LED Color States

The LED matrix uses colors to indicate different states:

- **Yellow**: Booting / Initializing
- **Blue**: Searching for Bluetooth device
- **Green**: Ready / Playing music
- **Orange**: Warning (Bluetooth not found, continuing anyway)
- **Red**: Error
- **Cyan**: Browsing folders

### Joystick Controls

#### During Browsing:

- **UP**: Previous folder
- **DOWN**: Next folder
- **MIDDLE (press)**: Select folder and start playing
- **LEFT**: Go back to parent folder

#### During Playback:

- **MIDDLE (press)**: Play/Pause
- **UP**: Previous track
- **DOWN/RIGHT**: Next track
- **LEFT**: Stop and return to folder browsing

### Boot Sequence

1. **Yellow LED**: System booting
2. **"Music Box"** message scrolls
3. **"Mounting NAS..."**: Connecting to Synology
4. **"Starting MPD..."**: Starting music player
5. **Blue Bluetooth icon**: Searching for headphones
6. **"BT Connected!"**: Bluetooth connected successfully
7. **Green check mark**: Ready to use
8. **"Ready! Press any button"**: Waiting for user input

Press any button to start browsing your music!

## File Structure

```
/home/pi/musicbox/
├── sense_hat_driver.py    # Sense HAT API and test mode
├── musicbox.py            # Main application
├── config.ini             # Configuration file
├── musicbox.service       # Systemd service file
├── install.sh             # Installation script
└── README.md              # This file

/etc/systemd/system/
└── musicbox.service       # Systemd service (symlink)

/mnt/synology_music/       # Mount point for NAS share
```

## Configuration Reference

### config.ini Sections

#### [Synology]
- `host`: IP address or hostname of Synology NAS
- `share_name`: Name of the music share
- `share_path`: Subdirectory on the share (optional)
- `mount_point`: Local mount point (default: /mnt/synology_music)
- `username`: Username for authentication (leave empty for guest)
- `password`: Password for authentication

#### [Bluetooth]
- `device_name`: Name of Bluetooth device (e.g., "JBL")
- `device_mac`: MAC address (optional, for faster connection)
- `auto_connect`: Attempt Bluetooth connection on startup
- `connection_timeout`: Timeout in seconds

#### [MPD]
- `host`: MPD server host (default: localhost)
- `port`: MPD server port (default: 6600)
- `music_directory`: Music directory path

#### [Display]
- `rotation`: LED matrix rotation (0, 90, 180, or 270)
- `low_light`: Enable low light mode (true/false)
- `scroll_speed`: Text scroll speed (lower = faster)

#### [System]
- `debug`: Enable debug logging
- `log_file`: Path to log file
- `auto_start`: Auto-start on boot

## Troubleshooting

### Bluetooth Won't Connect

1. Check Bluetooth is enabled:
   ```bash
   sudo systemctl status bluetooth
   ```

2. Verify device is paired and trusted:
   ```bash
   bluetoothctl devices
   bluetoothctl info XX:XX:XX:XX:XX:XX
   ```

3. Check PulseAudio:
   ```bash
   pactl list sinks short
   ```

### Synology Mount Fails

1. Test manual mount:
   ```bash
   sudo mount -t cifs //192.168.1.100/music /mnt/synology_music -o guest
   ```

2. Check network connectivity:
   ```bash
   ping 192.168.1.100
   ```

3. Verify share name and permissions on Synology

### MPD Issues

1. Check MPD status:
   ```bash
   sudo systemctl status mpd
   mpc status
   ```

2. Update MPD database:
   ```bash
   mpc update
   ```

3. Check MPD logs:
   ```bash
   sudo tail -f /var/log/mpd/mpd.log
   ```

### Sense HAT Not Working

1. Verify Sense HAT is properly connected
2. Check I2C is enabled:
   ```bash
   sudo raspi-config
   # Interface Options -> I2C -> Enable
   ```

3. Test Sense HAT:
   ```bash
   python3 -c "from sense_hat import SenseHat; s = SenseHat(); s.show_message('OK')"
   ```

### Service Won't Start

1. Check service status:
   ```bash
   sudo systemctl status musicbox
   ```

2. View logs:
   ```bash
   sudo journalctl -u musicbox -f
   ```

3. Check log file:
   ```bash
   tail -f /var/log/musicbox.log
   ```

## Advanced Configuration

### Auto-Mount on Boot

To automatically mount the Synology share on boot, add to `/etc/fstab`:

```bash
//192.168.1.100/music /mnt/synology_music cifs guest,ro,x-systemd.automount 0 0
```

For authenticated access:

```bash
//192.168.1.100/music /mnt/synology_music cifs username=user,password=pass,ro,x-systemd.automount 0 0
```

### Custom Icons

You can add custom icons to the Sense HAT driver by editing `sense_hat_driver.py` and adding to the `icons` dictionary in the `show_icon()` method.

### Rotation

If your Sense HAT is mounted rotated, adjust the rotation in `config.ini`:

```ini
[Display]
rotation = 180  # 0, 90, 180, or 270
```

## API Reference

### SenseHatDriver Class

```python
from sense_hat_driver import SenseHatDriver

driver = SenseHatDriver()

# Display text
driver.show_text("Hello", text_color=driver.COLOR_GREEN)

# Show icon
driver.show_icon('play')  # 'play', 'pause', 'music', 'bluetooth', etc.

# Show status
driver.show_status('ready', duration=1.0)

# Get joystick input
direction = driver.wait_for_joystick()  # Blocking
direction = driver.get_joystick_event()  # Non-blocking

# Control display
driver.clear_display()
driver.fill_screen(driver.COLOR_BLUE)
driver.set_pixel(0, 0, driver.COLOR_RED)
```

## Development

### Testing Changes

1. Stop the service:
   ```bash
   sudo systemctl stop musicbox
   ```

2. Run manually:
   ```bash
   cd /home/pi/musicbox
   python3 musicbox.py
   ```

3. View logs in real-time

### Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues.

## License

MIT License - Feel free to use and modify for your own projects.

## Credits

- Built for Raspberry Pi 4 with Sense HAT
- Uses MPD (Music Player Daemon) for playback
- Inspired by the need for a simple, headless music player

## Support

For issues, questions, or suggestions, please open an issue on GitHub or contact the maintainer.

---

**Enjoy your headless Music Box!** 🎵🎧
