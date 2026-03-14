#!/bin/bash
# ============================================================
# Sheild360 - Secure Google Login Installer for CyberPanel
# ============================================================

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

CYBERPANEL_DIR="/usr/local/CyberCP"
GOOGLE_AUTH_DIR="${CYBERPANEL_DIR}/googleAuth"
CYBERPANEL_URLS="${CYBERPANEL_DIR}/CyberCP/urls.py"
CYBERPANEL_SETTINGS="${CYBERPANEL_DIR}/CyberCP/settings.py"

echo -e "${CYAN}"
echo "╔══════════════════════════════════════════════════════════╗"
echo "║        Sheild360 - Secure Google Login                    ║"
echo "║        CyberPanel Authentication Module                 ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo -e "${RED}Error: Please run as root (sudo)${NC}"
    exit 1
fi

# Check if CyberPanel is installed
if [ ! -d "$CYBERPANEL_DIR" ]; then
    echo -e "${RED}Error: CyberPanel not found at ${CYBERPANEL_DIR}${NC}"
    echo "Please ensure CyberPanel is installed before running this script."
    exit 1
fi

echo -e "${GREEN}[1/7]${NC} Installing Python dependencies..."
pip3 install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client requests 2>/dev/null || \
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client requests

echo -e "${GREEN}[2/7]${NC} Copying Google Auth module to CyberPanel..."
# Copy the googleAuth app
cp -r googleAuth "${CYBERPANEL_DIR}/"
cp config.json "${GOOGLE_AUTH_DIR}/config.json"

echo -e "${GREEN}[3/7]${NC} Registering Django app..."
# Add googleAuth to INSTALLED_APPS if not already there
if ! grep -q "'googleAuth'" "$CYBERPANEL_SETTINGS"; then
    sed -i "/INSTALLED_APPS/,/]/ s/]/'googleAuth',\n]/" "$CYBERPANEL_SETTINGS"
    echo -e "  ${GREEN}Added googleAuth to INSTALLED_APPS${NC}"
else
    echo -e "  ${YELLOW}googleAuth already in INSTALLED_APPS${NC}"
fi

echo -e "${GREEN}[4/7]${NC} Configuring URL routes..."
# Add Google auth URL pattern if not already there
if ! grep -q "google/" "$CYBERPANEL_URLS"; then
    # Add the import and URL pattern
    sed -i "s|from django.urls import|from django.urls import include,|" "$CYBERPANEL_URLS" 2>/dev/null || true

    # Add URL pattern before the last urlpatterns entry
    GOOGLE_URL="    path('google/', include('googleAuth.urls')),"
    if grep -q "urlpatterns" "$CYBERPANEL_URLS"; then
        sed -i "/urlpatterns *= *\[/a\\${GOOGLE_URL}" "$CYBERPANEL_URLS"
        echo -e "  ${GREEN}Added Google auth URL route${NC}"
    fi
else
    echo -e "  ${YELLOW}Google auth URL route already exists${NC}"
fi

echo -e "${GREEN}[5/7]${NC} Running database migrations..."
cd "$CYBERPANEL_DIR"
python manage.py migrate googleAuth 2>/dev/null || python3 manage.py migrate googleAuth

echo -e "${GREEN}[6/7]${NC} Setting file permissions..."
chown -R nobody:nobody "${GOOGLE_AUTH_DIR}" 2>/dev/null || \
chown -R www-data:www-data "${GOOGLE_AUTH_DIR}" 2>/dev/null || true
chmod 600 "${GOOGLE_AUTH_DIR}/config.json"

echo -e "${GREEN}[7/7]${NC} Restarting LiteSpeed..."
systemctl restart lscpd 2>/dev/null || \
/usr/local/lsws/bin/lswsctrl restart 2>/dev/null || true

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════════╗"
echo -e "║              Installation Complete!                      ║"
echo -e "╚══════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${YELLOW}Next Steps:${NC}"
echo ""
echo -e "  ${BLUE}1.${NC} Go to Google Cloud Console: https://console.cloud.google.com"
echo -e "  ${BLUE}2.${NC} Create OAuth 2.0 credentials (Web Application type)"
echo -e "  ${BLUE}3.${NC} Set the authorized redirect URI to:"
echo -e "     ${GREEN}https://your-domain:8090/google/callback${NC}"
echo -e "  ${BLUE}4.${NC} Edit the config file with your credentials:"
echo -e "     ${GREEN}nano ${GOOGLE_AUTH_DIR}/config.json${NC}"
echo -e "  ${BLUE}5.${NC} Add allowed emails or domains to config.json"
echo -e "  ${BLUE}6.${NC} Access the login page at:"
echo -e "     ${GREEN}https://your-domain:8090/google/${NC}"
echo ""
echo -e "${YELLOW}Manage users with:${NC}"
echo -e "  cd ${CYBERPANEL_DIR} && python manage.py google_auth_manage list"
echo -e "  cd ${CYBERPANEL_DIR} && python manage.py google_auth_manage add --email user@gmail.com"
echo ""
