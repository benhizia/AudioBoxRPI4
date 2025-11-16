#!/usr/bin/env python3
"""
Raspberry Pi Music Box Application
Headless music player using Sense HAT for control and feedback
"""

import os
import sys
import time
import subprocess
import configparser
import logging
from pathlib import Path
from mpd import MPDClient

from sense_hat_driver import SenseHatDriver


class BluetoothManager:
    """Manages Bluetooth device connection and audio routing"""

    def __init__(self, device_name, device_mac=None, timeout=30):
        self.device_name = device_name
        self.device_mac = device_mac
        self.timeout = timeout
        self.connected_mac = None

    def find_device(self):
        """Find Bluetooth device by name

        Returns:
            MAC address if found, None otherwise
        """
        try:
            # Scan for devices
            result = subprocess.run(
                ['bluetoothctl', 'devices'],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:
                for line in result.stdout.split('\n'):
                    if self.device_name.lower() in line.lower():
                        # Extract MAC address (format: "Device XX:XX:XX:XX:XX:XX Name")
                        parts = line.split()
                        if len(parts) >= 2:
                            return parts[1]
        except Exception as e:
            logging.error(f"Error finding Bluetooth device: {e}")

        return self.device_mac if self.device_mac else None

    def is_connected(self):
        """Check if Bluetooth device is connected

        Returns:
            Boolean indicating connection status
        """
        try:
            result = subprocess.run(
                ['bluetoothctl', 'info', self.connected_mac or ''],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode == 0:
                return 'Connected: yes' in result.stdout

        except Exception as e:
            logging.debug(f"Error checking Bluetooth connection: {e}")

        return False

    def connect(self):
        """Attempt to connect to Bluetooth device

        Returns:
            Boolean indicating success
        """
        logging.info(f"Attempting to connect to {self.device_name}...")

        # Find device
        mac = self.find_device()
        if not mac:
            logging.warning(f"Device {self.device_name} not found")
            return False

        self.connected_mac = mac
        logging.info(f"Found device at {mac}")

        # Power on Bluetooth
        subprocess.run(['bluetoothctl', 'power', 'on'], capture_output=True)
        time.sleep(1)

        # Connect to device
        try:
            result = subprocess.run(
                ['bluetoothctl', 'connect', mac],
                capture_output=True,
                text=True,
                timeout=self.timeout
            )

            if result.returncode == 0 or 'Connected: yes' in result.stdout:
                logging.info("Bluetooth connected successfully")
                time.sleep(2)  # Wait for audio profile to initialize
                return True

        except subprocess.TimeoutExpired:
            logging.warning("Bluetooth connection timeout")
        except Exception as e:
            logging.error(f"Error connecting to Bluetooth: {e}")

        return False

    def set_audio_output(self):
        """Set Bluetooth as default audio output

        Returns:
            Boolean indicating success
        """
        try:
            # Set Bluetooth as sink using pactl
            result = subprocess.run(
                ['pactl', 'list', 'short', 'sinks'],
                capture_output=True,
                text=True
            )

            for line in result.stdout.split('\n'):
                if 'bluez' in line.lower():
                    sink_name = line.split()[1]
                    subprocess.run(
                        ['pactl', 'set-default-sink', sink_name],
                        capture_output=True
                    )
                    logging.info(f"Set audio output to: {sink_name}")
                    return True

        except Exception as e:
            logging.error(f"Error setting audio output: {e}")

        return False


class MusicPlayer:
    """Manages MPD music playback"""

    def __init__(self, host='localhost', port=6600, music_dir='/mnt/synology_music'):
        self.host = host
        self.port = port
        self.music_dir = music_dir
        self.client = None
        self.current_folder = []
        self.folder_contents = []
        self.selected_index = 0

    def connect(self):
        """Connect to MPD server

        Returns:
            Boolean indicating success
        """
        try:
            self.client = MPDClient()
            self.client.timeout = 10
            self.client.connect(self.host, self.port)
            logging.info("Connected to MPD")
            return True
        except Exception as e:
            logging.error(f"Error connecting to MPD: {e}")
            return False

    def disconnect(self):
        """Disconnect from MPD server"""
        if self.client:
            try:
                self.client.close()
                self.client.disconnect()
            except:
                pass

    def update_database(self):
        """Update MPD database"""
        try:
            if self.client:
                self.client.update()
                logging.info("MPD database updated")
        except Exception as e:
            logging.error(f"Error updating MPD database: {e}")

    def get_folders(self, path=''):
        """Get folders in the current path

        Args:
            path: Path relative to music directory

        Returns:
            List of folder names
        """
        folders = []
        try:
            if self.client:
                items = self.client.lsinfo(path)
                for item in items:
                    if 'directory' in item:
                        folder_name = item['directory']
                        if path:
                            folder_name = folder_name.replace(path + '/', '')
                        folders.append(folder_name)
        except Exception as e:
            logging.error(f"Error getting folders: {e}")

        return folders

    def play_folder(self, folder_path):
        """Play all music in a folder

        Args:
            folder_path: Path to folder relative to music directory

        Returns:
            Boolean indicating success
        """
        try:
            if self.client:
                # Clear current playlist
                self.client.clear()

                # Add all songs from folder
                self.client.add(folder_path)

                # Start playing
                self.client.play(0)

                logging.info(f"Playing folder: {folder_path}")
                return True

        except Exception as e:
            logging.error(f"Error playing folder: {e}")

        return False

    def play_pause(self):
        """Toggle play/pause"""
        try:
            if self.client:
                status = self.client.status()
                if status['state'] == 'play':
                    self.client.pause(1)
                else:
                    self.client.pause(0)
        except Exception as e:
            logging.error(f"Error toggling play/pause: {e}")

    def next_track(self):
        """Skip to next track"""
        try:
            if self.client:
                self.client.next()
        except Exception as e:
            logging.error(f"Error skipping track: {e}")

    def previous_track(self):
        """Go to previous track"""
        try:
            if self.client:
                self.client.previous()
        except Exception as e:
            logging.error(f"Error going to previous track: {e}")

    def get_current_song(self):
        """Get current playing song info

        Returns:
            Dictionary with song info or None
        """
        try:
            if self.client:
                return self.client.currentsong()
        except Exception as e:
            logging.error(f"Error getting current song: {e}")

        return None

    def get_status(self):
        """Get player status

        Returns:
            Dictionary with status info or None
        """
        try:
            if self.client:
                return self.client.status()
        except Exception as e:
            logging.error(f"Error getting status: {e}")

        return None


class MusicBoxApp:
    """Main Music Box Application"""

    # Application states
    STATE_INIT = 'init'
    STATE_BLUETOOTH_WAIT = 'bluetooth_wait'
    STATE_BLUETOOTH_ERROR = 'bluetooth_error'
    STATE_READY = 'ready'
    STATE_BROWSE = 'browse'
    STATE_PLAYING = 'playing'

    def __init__(self, config_file='config.ini'):
        # Load configuration
        self.config = configparser.ConfigParser()
        self.config.read(config_file)

        # Setup logging
        log_level = logging.DEBUG if self.config.getboolean('System', 'debug', fallback=False) else logging.INFO
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.config.get('System', 'log_file', fallback='/var/log/musicbox.log')),
                logging.StreamHandler()
            ]
        )

        # Initialize components
        self.driver = SenseHatDriver()
        self.driver.set_rotation(self.config.getint('Display', 'rotation', fallback=0))
        self.driver.set_low_light(self.config.getboolean('Display', 'low_light', fallback=False))

        self.bluetooth = BluetoothManager(
            device_name=self.config.get('Bluetooth', 'device_name'),
            device_mac=self.config.get('Bluetooth', 'device_mac', fallback=None),
            timeout=self.config.getint('Bluetooth', 'connection_timeout', fallback=30)
        )

        self.player = MusicPlayer(
            host=self.config.get('MPD', 'host', fallback='localhost'),
            port=self.config.getint('MPD', 'port', fallback=6600),
            music_dir=self.config.get('Synology', 'mount_point', fallback='/mnt/synology_music')
        )

        self.scroll_speed = self.config.getfloat('Display', 'scroll_speed', fallback=0.05)
        self.state = self.STATE_INIT
        self.current_path = ''
        self.folder_list = []
        self.selected_index = 0

    def show_message(self, text, color=None):
        """Show scrolling message on LED matrix"""
        if color is None:
            color = self.driver.COLOR_WHITE
        self.driver.show_text(text, text_color=color, scroll_speed=self.scroll_speed)

    def mount_synology_share(self):
        """Mount Synology NAS share

        Returns:
            Boolean indicating success
        """
        try:
            mount_point = self.config.get('Synology', 'mount_point')
            host = self.config.get('Synology', 'host')
            share_name = self.config.get('Synology', 'share_name')
            username = self.config.get('Synology', 'username', fallback='')
            password = self.config.get('Synology', 'password', fallback='')

            # Create mount point if it doesn't exist
            Path(mount_point).mkdir(parents=True, exist_ok=True)

            # Check if already mounted
            result = subprocess.run(
                ['mountpoint', '-q', mount_point],
                capture_output=True
            )

            if result.returncode == 0:
                logging.info("Synology share already mounted")
                return True

            # Build mount command
            share_path = f"//{host}/{share_name}"
            mount_opts = "ro"  # Read-only

            if username:
                mount_opts += f",username={username}"
                if password:
                    mount_opts += f",password={password}"
            else:
                mount_opts += ",guest"

            # Mount the share
            result = subprocess.run(
                ['sudo', 'mount', '-t', 'cifs', share_path, mount_point, '-o', mount_opts],
                capture_output=True,
                text=True
            )

            if result.returncode == 0:
                logging.info(f"Mounted Synology share at {mount_point}")
                return True
            else:
                logging.error(f"Failed to mount share: {result.stderr}")

        except Exception as e:
            logging.error(f"Error mounting Synology share: {e}")

        return False

    def init_bluetooth(self):
        """Initialize Bluetooth connection"""
        self.state = self.STATE_BLUETOOTH_WAIT
        self.driver.show_icon('bluetooth')
        time.sleep(1)

        self.show_message("Searching BT...", self.driver.COLOR_BLUE)

        if self.bluetooth.connect():
            # Connection successful
            time.sleep(1)
            if self.bluetooth.set_audio_output():
                self.driver.show_icon('check')
                time.sleep(1)
                self.show_message("BT Connected!", self.driver.COLOR_GREEN)
                return True
            else:
                self.show_message("BT Audio Fail", self.driver.COLOR_ORANGE)
                time.sleep(2)

        self.state = self.STATE_BLUETOOTH_ERROR
        self.driver.show_icon('error')
        time.sleep(1)
        self.show_message("BT Not Found", self.driver.COLOR_RED)
        return False

    def browse_folders(self):
        """Browse music folders"""
        self.state = self.STATE_BROWSE

        # Load folders at current path
        self.folder_list = self.player.get_folders(self.current_path)

        if not self.folder_list:
            self.show_message("No folders", self.driver.COLOR_YELLOW)
            return

        self.selected_index = 0

        while self.state == self.STATE_BROWSE:
            # Show current selection
            current_folder = self.folder_list[self.selected_index]
            folder_name = os.path.basename(current_folder)

            self.driver.show_text(
                f"{self.selected_index + 1}/{len(self.folder_list)}: {folder_name}",
                text_color=self.driver.COLOR_CYAN,
                scroll_speed=self.scroll_speed
            )

            # Wait for input
            direction = self.driver.wait_for_joystick(timeout=0.5)

            if direction == 'down':
                # Next folder
                self.selected_index = (self.selected_index + 1) % len(self.folder_list)

            elif direction == 'up':
                # Previous folder
                self.selected_index = (self.selected_index - 1) % len(self.folder_list)

            elif direction == 'middle':
                # Select folder - start playing
                selected_folder = self.folder_list[self.selected_index]
                self.play_selected_folder(selected_folder)
                break

            elif direction == 'left':
                # Go back to parent folder
                if self.current_path:
                    self.current_path = os.path.dirname(self.current_path)
                    self.browse_folders()
                    break
                else:
                    # Already at root, can't go back
                    self.driver.show_letter('!', self.driver.COLOR_YELLOW)
                    time.sleep(0.3)

    def play_selected_folder(self, folder_path):
        """Play the selected folder"""
        self.state = self.STATE_PLAYING

        folder_name = os.path.basename(folder_path)
        self.show_message(f"Loading {folder_name}...", self.driver.COLOR_GREEN)

        if self.player.play_folder(folder_path):
            self.driver.show_icon('play')
            time.sleep(1)
            self.playback_control()
        else:
            self.show_message("Play Error", self.driver.COLOR_RED)
            time.sleep(2)
            self.state = self.STATE_BROWSE

    def playback_control(self):
        """Control music playback"""
        while self.state == self.STATE_PLAYING:
            # Show current song info
            song = self.player.get_current_song()
            if song:
                title = song.get('title', song.get('file', 'Unknown'))
                artist = song.get('artist', '')
                display_text = f"{artist} - {title}" if artist else title
                self.driver.show_text(
                    display_text,
                    text_color=self.driver.COLOR_GREEN,
                    scroll_speed=self.scroll_speed
                )

            # Wait for input
            direction = self.driver.wait_for_joystick(timeout=0.5)

            if direction == 'middle':
                # Play/Pause
                self.player.play_pause()
                status = self.player.get_status()
                if status and status['state'] == 'pause':
                    self.driver.show_icon('pause')
                else:
                    self.driver.show_icon('play')
                time.sleep(0.5)

            elif direction == 'right':
                # Next track
                self.player.next_track()
                self.driver.show_letter('>', self.driver.COLOR_GREEN)
                time.sleep(0.3)

            elif direction == 'down':
                # Next track (alternative)
                self.player.next_track()
                self.driver.show_letter('>', self.driver.COLOR_GREEN)
                time.sleep(0.3)

            elif direction == 'up':
                # Previous track
                self.player.previous_track()
                self.driver.show_letter('<', self.driver.COLOR_GREEN)
                time.sleep(0.3)

            elif direction == 'left':
                # Stop and return to browse
                self.player.client.stop()
                self.state = self.STATE_BROWSE
                self.browse_folders()
                break

    def run(self):
        """Main application loop"""
        try:
            # Boot sequence
            logging.info("Music Box starting...")
            self.driver.show_status('booting', duration=1)
            self.show_message("Music Box", self.driver.COLOR_YELLOW)

            # Mount Synology share
            self.show_message("Mounting NAS...", self.driver.COLOR_YELLOW)
            if not self.mount_synology_share():
                self.show_message("NAS Mount Fail", self.driver.COLOR_RED)
                time.sleep(3)
                # Continue anyway, maybe it's already mounted or not needed

            # Connect to MPD
            self.show_message("Starting MPD...", self.driver.COLOR_YELLOW)
            if not self.player.connect():
                self.show_message("MPD Error", self.driver.COLOR_RED)
                time.sleep(3)
                return

            # Update MPD database
            self.player.update_database()

            # Initialize Bluetooth if enabled
            if self.config.getboolean('Bluetooth', 'auto_connect', fallback=True):
                if not self.init_bluetooth():
                    # Bluetooth failed - ask user if they want to continue
                    self.show_message("Continue? Press UP", self.driver.COLOR_YELLOW)

                    start_time = time.time()
                    while time.time() - start_time < 10:
                        direction = self.driver.wait_for_joystick(timeout=1)
                        if direction == 'up':
                            break
                        elif direction == 'down':
                            self.show_message("Exiting...", self.driver.COLOR_RED)
                            return
                    else:
                        # Timeout - retry Bluetooth
                        if not self.init_bluetooth():
                            self.show_message("Start anyway...", self.driver.COLOR_ORANGE)
                            time.sleep(2)

            # Ready to use
            self.state = self.STATE_READY
            self.driver.show_status('ready', duration=1)
            self.show_message("Ready! Press any button", self.driver.COLOR_GREEN)

            # Wait for user to start browsing
            self.driver.wait_for_joystick()

            # Start browsing
            self.browse_folders()

        except KeyboardInterrupt:
            logging.info("Music Box stopped by user")
            self.show_message("Goodbye!", self.driver.COLOR_BLUE)

        except Exception as e:
            logging.error(f"Error in Music Box: {e}")
            import traceback
            traceback.print_exc()
            self.show_message("Error!", self.driver.COLOR_RED)

        finally:
            self.cleanup()

    def cleanup(self):
        """Clean up resources"""
        logging.info("Cleaning up...")
        self.player.disconnect()
        self.driver.clear_display()


if __name__ == "__main__":
    app = MusicBoxApp()
    app.run()
