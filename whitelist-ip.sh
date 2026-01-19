#!/bin/bash

# IP Whitelist Management Script for vLLM Server
# Usage: ./whitelist-ip.sh add <IP> [description]
#        ./whitelist-ip.sh remove <IP>
#        ./whitelist-ip.sh list

NGINX_CONFIG="/etc/nginx/sites-available/vl.jamesalvarez.co.uk"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

show_help() {
    echo "IP Whitelist Management for vLLM Server"
    echo ""
    echo "Usage:"
    echo "  $0 add <IP> [description]    - Add IP to whitelist"
    echo "  $0 remove <IP>               - Remove IP from whitelist"
    echo "  $0 list                      - List all whitelisted IPs"
    echo ""
    echo "Examples:"
    echo "  $0 add 192.168.1.100 \"Office network\""
    echo "  $0 remove 192.168.1.100"
    echo "  $0 list"
}

validate_ip() {
    local ip=$1
    if [[ $ip =~ ^[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}$ ]]; then
        IFS='.' read -ra ADDR <<< "$ip"
        for i in "${ADDR[@]}"; do
            if [[ $i -gt 255 ]]; then
                return 1
            fi
        done
        return 0
    else
        return 1
    fi
}

add_ip() {
    local ip=$1
    local description=${2:-"Added via script"}
    
    # Validate IP
    if ! validate_ip "$ip"; then
        echo -e "${RED}Error: Invalid IP address format: $ip${NC}"
        exit 1
    fi
    
    # Check if IP already exists
    if grep -q "$ip/32" "$NGINX_CONFIG"; then
        echo -e "${YELLOW}IP $ip is already whitelisted${NC}"
        exit 0
    fi
    
    echo "Adding IP $ip to whitelist..."
    
    # Add IP after the comment line
    sudo sed -i "/# James's approved IP addresses:/a\\    $ip/32 1;      # $description" "$NGINX_CONFIG"
    
    # Test and reload nginx
    if sudo nginx -t >/dev/null 2>&1; then
        sudo systemctl reload nginx
        echo -e "${GREEN}✅ IP $ip successfully added to whitelist${NC}"
        echo "The IP can now access https://vl.jamesalvarez.co.uk"
    else
        echo -e "${RED}❌ Nginx configuration error. Rolling back...${NC}"
        # Remove the added line
        sudo sed -i "/$ip\/32/d" "$NGINX_CONFIG"
        exit 1
    fi
}

remove_ip() {
    local ip=$1
    
    # Validate IP
    if ! validate_ip "$ip"; then
        echo -e "${RED}Error: Invalid IP address format: $ip${NC}"
        exit 1
    fi
    
    # Check if IP exists
    if ! grep -q "$ip/32" "$NGINX_CONFIG"; then
        echo -e "${YELLOW}IP $ip is not in the whitelist${NC}"
        exit 0
    fi
    
    echo "Removing IP $ip from whitelist..."
    
    # Remove the IP line
    sudo sed -i "/$ip\/32.*1;/d" "$NGINX_CONFIG"
    
    # Test and reload nginx
    if sudo nginx -t >/dev/null 2>&1; then
        sudo systemctl reload nginx
        echo -e "${GREEN}✅ IP $ip successfully removed from whitelist${NC}"
    else
        echo -e "${RED}❌ Nginx configuration error${NC}"
        exit 1
    fi
}

list_ips() {
    echo "Current IP Whitelist:"
    echo "===================="
    
    # Extract and format IP addresses from nginx config
    grep -E "^[[:space:]]+[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+/32.*1;" "$NGINX_CONFIG" | \
    sed 's/^[[:space:]]*//' | \
    while read line; do
        ip=$(echo "$line" | cut -d'/' -f1)
        comment=$(echo "$line" | sed 's/.*# //')
        printf "%-15s - %s\n" "$ip" "$comment"
    done
    
    echo ""
    echo "Server: https://vl.jamesalvarez.co.uk"
}

# Check if script is run as root or with sudo for nginx operations
if [[ $EUID -ne 0 && $1 != "list" ]]; then
    echo -e "${RED}This script requires sudo privileges to modify nginx configuration${NC}"
    echo "Please run with: sudo $0 $*"
    exit 1
fi

# Main script logic
case $1 in
    add)
        if [[ -z $2 ]]; then
            echo -e "${RED}Error: IP address required${NC}"
            show_help
            exit 1
        fi
        add_ip "$2" "$3"
        ;;
    remove)
        if [[ -z $2 ]]; then
            echo -e "${RED}Error: IP address required${NC}"
            show_help
            exit 1
        fi
        remove_ip "$2"
        ;;
    list)
        list_ips
        ;;
    -h|--help|help)
        show_help
        ;;
    *)
        echo -e "${RED}Error: Unknown command '$1'${NC}"
        show_help
        exit 1
        ;;
esac