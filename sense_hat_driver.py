#!/usr/bin/env python3
"""
Sense HAT Driver for Raspberry Pi Music Box
Provides API for LED matrix display and joystick input
Run standalone for testing, import as module for integration
"""

import time
from sense_hat import SenseHat, ACTION_PRESSED, ACTION_HELD, ACTION_RELEASED


class SenseHatDriver:
    """Driver class for Sense HAT LED matrix and joystick control"""

    # Color definitions
    COLOR_OFF = (0, 0, 0)
    COLOR_RED = (255, 0, 0)
    COLOR_GREEN = (0, 255, 0)
    COLOR_BLUE = (0, 0, 255)
    COLOR_YELLOW = (255, 255, 0)
    COLOR_CYAN = (0, 255, 255)
    COLOR_MAGENTA = (255, 0, 255)
    COLOR_WHITE = (255, 255, 255)
    COLOR_ORANGE = (255, 165, 0)
    COLOR_PURPLE = (128, 0, 128)

    def __init__(self):
        """Initialize the Sense HAT"""
        self.sense = SenseHat()
        self.sense.clear()
        self.sense.low_light = False

        # Joystick state tracking
        self.last_direction = None
        self.joystick_callback = None

    def clear_display(self, color=None):
        """Clear the LED matrix

        Args:
            color: Optional RGB tuple (r, g, b) to set background color
        """
        if color:
            self.sense.clear(color)
        else:
            self.sense.clear()

    def show_text(self, text, text_color=None, back_color=None, scroll_speed=0.05):
        """Display scrolling text on the LED matrix

        Args:
            text: String to display
            text_color: RGB tuple for text color (default: white)
            back_color: RGB tuple for background color (default: black)
            scroll_speed: Delay between scroll steps in seconds (default: 0.05 for fast)
        """
        if text_color is None:
            text_color = self.COLOR_WHITE
        if back_color is None:
            back_color = self.COLOR_OFF

        self.sense.show_message(
            text,
            scroll_speed=scroll_speed,
            text_colour=text_color,
            back_colour=back_color
        )

    def show_letter(self, letter, text_color=None, back_color=None):
        """Display a single letter on the LED matrix

        Args:
            letter: Single character to display
            text_color: RGB tuple for text color (default: white)
            back_color: RGB tuple for background color (default: black)
        """
        if text_color is None:
            text_color = self.COLOR_WHITE
        if back_color is None:
            back_color = self.COLOR_OFF

        self.sense.show_letter(
            letter,
            text_colour=text_color,
            back_colour=back_color
        )

    def set_pixel(self, x, y, color):
        """Set a single pixel on the LED matrix

        Args:
            x: X coordinate (0-7)
            y: Y coordinate (0-7)
            color: RGB tuple (r, g, b)
        """
        self.sense.set_pixel(x, y, color)

    def set_pixels(self, pixel_list):
        """Set all 64 pixels at once

        Args:
            pixel_list: List of 64 RGB tuples
        """
        self.sense.set_pixels(pixel_list)

    def fill_screen(self, color):
        """Fill entire screen with a color

        Args:
            color: RGB tuple (r, g, b)
        """
        self.sense.clear(color)

    def show_icon(self, icon_name):
        """Show a predefined icon

        Args:
            icon_name: String name of icon ('heart', 'play', 'pause', 'music', etc.)
        """
        icons = {
            'heart': [
                self.COLOR_OFF, self.COLOR_RED, self.COLOR_RED, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_RED, self.COLOR_RED, self.COLOR_OFF,
                self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED,
                self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED,
                self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED,
                self.COLOR_OFF, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_RED, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_RED, self.COLOR_RED, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
            ],
            'play': [
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_GREEN, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_GREEN, self.COLOR_GREEN, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_GREEN, self.COLOR_GREEN, self.COLOR_GREEN, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_GREEN, self.COLOR_GREEN, self.COLOR_GREEN, self.COLOR_GREEN, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_GREEN, self.COLOR_GREEN, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_GREEN, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
            ],
            'pause': [
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_YELLOW, self.COLOR_YELLOW, self.COLOR_OFF, self.COLOR_YELLOW, self.COLOR_YELLOW, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_YELLOW, self.COLOR_YELLOW, self.COLOR_OFF, self.COLOR_YELLOW, self.COLOR_YELLOW, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_YELLOW, self.COLOR_YELLOW, self.COLOR_OFF, self.COLOR_YELLOW, self.COLOR_YELLOW, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_YELLOW, self.COLOR_YELLOW, self.COLOR_OFF, self.COLOR_YELLOW, self.COLOR_YELLOW, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_YELLOW, self.COLOR_YELLOW, self.COLOR_OFF, self.COLOR_YELLOW, self.COLOR_YELLOW, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_YELLOW, self.COLOR_YELLOW, self.COLOR_OFF, self.COLOR_YELLOW, self.COLOR_YELLOW, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
            ],
            'music': [
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_CYAN, self.COLOR_CYAN, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_CYAN, self.COLOR_OFF, self.COLOR_CYAN, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_CYAN, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_CYAN, self.COLOR_OFF,
                self.COLOR_CYAN, self.COLOR_CYAN, self.COLOR_CYAN, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_CYAN, self.COLOR_OFF,
                self.COLOR_CYAN, self.COLOR_OFF, self.COLOR_CYAN, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_CYAN, self.COLOR_OFF,
                self.COLOR_CYAN, self.COLOR_OFF, self.COLOR_CYAN, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_CYAN, self.COLOR_CYAN, self.COLOR_CYAN,
                self.COLOR_CYAN, self.COLOR_CYAN, self.COLOR_CYAN, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_CYAN, self.COLOR_OFF, self.COLOR_CYAN,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_CYAN, self.COLOR_CYAN, self.COLOR_CYAN,
            ],
            'bluetooth': [
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_BLUE, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_BLUE, self.COLOR_BLUE, self.COLOR_BLUE, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_BLUE, self.COLOR_OFF, self.COLOR_BLUE, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_BLUE, self.COLOR_BLUE, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_BLUE, self.COLOR_BLUE, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_BLUE, self.COLOR_OFF, self.COLOR_BLUE, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_BLUE, self.COLOR_BLUE, self.COLOR_BLUE, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_BLUE, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
            ],
            'check': [
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_GREEN, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_GREEN, self.COLOR_GREEN, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_GREEN, self.COLOR_GREEN, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_GREEN, self.COLOR_OFF, self.COLOR_GREEN, self.COLOR_GREEN, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_GREEN, self.COLOR_GREEN, self.COLOR_GREEN, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_GREEN, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
            ],
            'error': [
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_RED, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_RED, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_RED, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_RED, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_RED, self.COLOR_RED, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_RED, self.COLOR_RED, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_RED, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_RED, self.COLOR_OFF, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_RED, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_RED, self.COLOR_OFF,
                self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF, self.COLOR_OFF,
            ],
        }

        if icon_name in icons:
            self.set_pixels(icons[icon_name])
        else:
            raise ValueError(f"Unknown icon: {icon_name}")

    def show_status(self, status_type, duration=1.0):
        """Show a status indicator

        Args:
            status_type: Type of status ('booting', 'waiting', 'ready', 'error', 'bluetooth')
            duration: How long to display in seconds
        """
        status_colors = {
            'booting': self.COLOR_YELLOW,
            'waiting': self.COLOR_ORANGE,
            'ready': self.COLOR_GREEN,
            'error': self.COLOR_RED,
            'bluetooth': self.COLOR_BLUE,
        }

        if status_type in status_colors:
            self.fill_screen(status_colors[status_type])
            time.sleep(duration)
            self.clear_display()
        else:
            raise ValueError(f"Unknown status type: {status_type}")

    def wait_for_joystick(self, timeout=None):
        """Wait for a joystick event and return the direction

        Args:
            timeout: Maximum time to wait in seconds (None for infinite)

        Returns:
            String: 'up', 'down', 'left', 'right', or 'middle'
        """
        event = self.sense.stick.wait_for_event(emptybuffer=True, timeout=timeout)
        if event and event.action == ACTION_PRESSED:
            return event.direction
        return None

    def get_joystick_event(self):
        """Get the most recent joystick event (non-blocking)

        Returns:
            String: 'up', 'down', 'left', 'right', 'middle', or None
        """
        events = self.sense.stick.get_events()
        if events:
            # Get the most recent press event
            for event in reversed(events):
                if event.action == ACTION_PRESSED:
                    return event.direction
        return None

    def set_rotation(self, angle):
        """Set the display rotation

        Args:
            angle: Rotation angle (0, 90, 180, or 270)
        """
        self.sense.set_rotation(angle)

    def set_low_light(self, enabled):
        """Enable or disable low light mode

        Args:
            enabled: Boolean to enable/disable low light mode
        """
        self.sense.low_light = enabled


def run_test_mode():
    """Test mode - runs when script is executed standalone"""
    print("=" * 60)
    print("Sense HAT Driver - Test Mode")
    print("=" * 60)
    print("\nInitializing Sense HAT...")

    driver = SenseHatDriver()

    print("\n✓ Sense HAT initialized successfully!")
    print("\nTest 1: Display Colors")
    print("-" * 60)

    # Test status colors
    statuses = ['booting', 'waiting', 'ready', 'bluetooth', 'error']
    for status in statuses:
        print(f"Showing status: {status}")
        driver.show_status(status, duration=0.5)
        time.sleep(0.2)

    print("\n✓ Status colors test complete!")
    print("\nTest 2: Icons")
    print("-" * 60)

    # Test icons
    icons = ['heart', 'play', 'pause', 'music', 'bluetooth', 'check', 'error']
    for icon in icons:
        print(f"Showing icon: {icon}")
        driver.show_icon(icon)
        time.sleep(1)

    driver.clear_display()
    print("\n✓ Icons test complete!")

    print("\nTest 3: Joystick Input")
    print("-" * 60)
    print("Press each direction on the joystick:")
    print("- UP")
    print("- DOWN")
    print("- LEFT")
    print("- RIGHT")
    print("- MIDDLE (press the joystick button)")
    print("\nPress MIDDLE button to exit after testing all directions...\n")

    tested_directions = set()
    required_directions = {'up', 'down', 'left', 'right', 'middle'}

    while True:
        direction = driver.wait_for_joystick()
        if direction:
            tested_directions.add(direction)
            print(f"✓ Detected: {direction.upper()}")

            # Show the direction on the LED matrix
            driver.show_text(direction.upper(), text_color=driver.COLOR_GREEN, scroll_speed=0.03)

            # Exit if middle button is pressed and all directions tested
            if direction == 'middle' and len(tested_directions) >= 5:
                break

    print("\n✓ Joystick test complete!")
    print(f"✓ Tested directions: {', '.join(sorted(tested_directions))}")

    # Final success message
    print("\n" + "=" * 60)
    print("ALL TESTS PASSED!")
    print("=" * 60)
    driver.show_text("READY!", text_color=driver.COLOR_GREEN, scroll_speed=0.05)
    driver.clear_display()


if __name__ == "__main__":
    # Run test mode when executed standalone
    try:
        run_test_mode()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user.")
        driver = SenseHatDriver()
        driver.clear_display()
    except Exception as e:
        print(f"\n\nError during test: {e}")
        import traceback
        traceback.print_exc()
