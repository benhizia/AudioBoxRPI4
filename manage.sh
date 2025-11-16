#!/bin/bash
################################################################################
# Music Box Management Script
# Quick access to common management tasks
################################################################################

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

INSTALL_DIR="/home/pi/musicbox"

show_menu() {
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}Music Box Management${NC}"
    echo -e "${BLUE}================================${NC}"
    echo
    echo "1) Start Music Box"
    echo "2) Stop Music Box"
    echo "3) Restart Music Box"
    echo "4) View Status"
    echo "5) View Live Logs"
    echo "6) View Log File"
    echo "7) Test Sense HAT"
    echo "8) Run Music Box Manually"
    echo "9) Edit Configuration"
    echo "10) Bluetooth Control"
    echo "11) MPD Status"
    echo "12) Mount Synology Share"
    echo "13) Enable Auto-Start"
    echo "14) Disable Auto-Start"
    echo "0) Exit"
    echo
    read -p "Select option: " choice
    echo
}

case_handler() {
    case $1 in
        1)
            echo -e "${YELLOW}Starting Music Box...${NC}"
            sudo systemctl start musicbox
            echo -e "${GREEN}✓ Done${NC}"
            ;;
        2)
            echo -e "${YELLOW}Stopping Music Box...${NC}"
            sudo systemctl stop musicbox
            echo -e "${GREEN}✓ Done${NC}"
            ;;
        3)
            echo -e "${YELLOW}Restarting Music Box...${NC}"
            sudo systemctl restart musicbox
            echo -e "${GREEN}✓ Done${NC}"
            ;;
        4)
            echo -e "${YELLOW}Music Box Status:${NC}"
            sudo systemctl status musicbox
            ;;
        5)
            echo -e "${YELLOW}Viewing live logs (Ctrl+C to exit)...${NC}"
            echo
            sudo journalctl -u musicbox -f
            ;;
        6)
            echo -e "${YELLOW}Viewing log file...${NC}"
            echo
            tail -n 50 /var/log/musicbox.log
            ;;
        7)
            echo -e "${YELLOW}Testing Sense HAT (Ctrl+C to exit)...${NC}"
            echo
            cd "$INSTALL_DIR"
            python3 sense_hat_driver.py
            ;;
        8)
            echo -e "${YELLOW}Running Music Box manually (Ctrl+C to exit)...${NC}"
            echo -e "${YELLOW}Note: Stop the service first if it's running${NC}"
            echo
            read -p "Continue? (y/N) " -n 1 -r
            echo
            if [[ $REPLY =~ ^[Yy]$ ]]; then
                cd "$INSTALL_DIR"
                python3 musicbox.py
            fi
            ;;
        9)
            echo -e "${YELLOW}Editing configuration...${NC}"
            nano "$INSTALL_DIR/config.ini"
            echo
            read -p "Restart Music Box to apply changes? (y/N) " -n 1 -r
            echo
            if [[ $REPLY =~ ^[Yy]$ ]]; then
                sudo systemctl restart musicbox
                echo -e "${GREEN}✓ Service restarted${NC}"
            fi
            ;;
        10)
            echo -e "${YELLOW}Bluetooth Control${NC}"
            echo
            bluetoothctl
            ;;
        11)
            echo -e "${YELLOW}MPD Status:${NC}"
            echo
            mpc status
            echo
            sudo systemctl status mpd
            ;;
        12)
            echo -e "${YELLOW}Mounting Synology share...${NC}"
            echo "This will use settings from config.ini"
            echo
            # Read config and mount
            CONFIG="$INSTALL_DIR/config.ini"
            if [ -f "$CONFIG" ]; then
                HOST=$(grep "^host" "$CONFIG" | cut -d'=' -f2 | tr -d ' ')
                SHARE=$(grep "^share_name" "$CONFIG" | cut -d'=' -f2 | tr -d ' ')
                MOUNT=$(grep "^mount_point" "$CONFIG" | cut -d'=' -f2 | tr -d ' ')

                echo "Mounting //$HOST/$SHARE to $MOUNT"
                sudo mkdir -p "$MOUNT"
                sudo mount -t cifs "//$HOST/$SHARE" "$MOUNT" -o guest,ro

                if [ $? -eq 0 ]; then
                    echo -e "${GREEN}✓ Mounted successfully${NC}"
                    echo "Contents:"
                    ls -la "$MOUNT" | head -20
                else
                    echo -e "${RED}✗ Mount failed${NC}"
                fi
            else
                echo -e "${RED}Config file not found${NC}"
            fi
            ;;
        13)
            echo -e "${YELLOW}Enabling auto-start...${NC}"
            sudo systemctl enable musicbox
            echo -e "${GREEN}✓ Music Box will start on boot${NC}"
            ;;
        14)
            echo -e "${YELLOW}Disabling auto-start...${NC}"
            sudo systemctl disable musicbox
            echo -e "${GREEN}✓ Auto-start disabled${NC}"
            ;;
        0)
            echo -e "${GREEN}Goodbye!${NC}"
            exit 0
            ;;
        *)
            echo -e "${RED}Invalid option${NC}"
            ;;
    esac
}

# Main loop
while true; do
    show_menu
    case_handler $choice
    echo
    read -p "Press Enter to continue..."
    clear
done
