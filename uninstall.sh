#!/bin/bash
# ============================================================
# Uninstall Google Sign-In from CyberPanel
# ============================================================

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

CYBERPANEL_DIR="/usr/local/CyberCP"
GOOGLE_AUTH_DIR="${CYBERPANEL_DIR}/googleAuth"
CYBERPANEL_URLS="${CYBERPANEL_DIR}/CyberCP/urls.py"
CYBERPANEL_SETTINGS="${CYBERPANEL_DIR}/CyberCP/settings.py"

if [ "$EUID" -ne 0 ]; then
    echo -e "${RED}Error: Please run as root (sudo)${NC}"
    exit 1
fi

echo -e "${YELLOW}Uninstalling Google Sign-In from CyberPanel...${NC}"

# Remove URL pattern
if grep -q "google/" "$CYBERPANEL_URLS" 2>/dev/null; then
    sed -i "/google.*googleAuth/d" "$CYBERPANEL_URLS"
    echo -e "${GREEN}Removed URL route${NC}"
fi

# Remove from INSTALLED_APPS
if grep -q "'googleAuth'" "$CYBERPANEL_SETTINGS" 2>/dev/null; then
    sed -i "/'googleAuth'/d" "$CYBERPANEL_SETTINGS"
    echo -e "${GREEN}Removed from INSTALLED_APPS${NC}"
fi

# Remove app directory
if [ -d "$GOOGLE_AUTH_DIR" ]; then
    rm -rf "$GOOGLE_AUTH_DIR"
    echo -e "${GREEN}Removed googleAuth directory${NC}"
fi

# Restart service
systemctl restart lscpd 2>/dev/null || true

echo -e "${GREEN}Uninstall complete.${NC}"
echo -e "${YELLOW}Note: The database table 'google_auth_users' was not removed.${NC}"
echo -e "${YELLOW}To remove it manually, run: DROP TABLE google_auth_users;${NC}"
