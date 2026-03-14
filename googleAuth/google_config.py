import json
import os

CONFIG_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'config.json')

# CyberPanel default config location
CYBERPANEL_CONFIG = '/usr/local/CyberCP/googleAuth/config.json'


def load_config():
    """Load configuration from config.json file."""
    config_path = CONFIG_FILE
    if os.path.exists(CYBERPANEL_CONFIG):
        config_path = CYBERPANEL_CONFIG

    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def get_config():
    """Get the full configuration dictionary."""
    return load_config()


def get_google_client_id():
    config = load_config()
    return config.get('GOOGLE_CLIENT_ID', '')


def get_google_client_secret():
    config = load_config()
    return config.get('GOOGLE_CLIENT_SECRET', '')


def get_google_redirect_uri():
    config = load_config()
    return config.get('GOOGLE_REDIRECT_URI', '')


def get_allowed_emails():
    config = load_config()
    return config.get('ALLOWED_EMAILS', [])


def get_allowed_domains():
    config = load_config()
    return config.get('ALLOWED_DOMAINS', [])


def allow_all_google_users():
    config = load_config()
    return config.get('ALLOW_ALL_GOOGLE_USERS', False)


def get_branding():
    config = load_config()
    return config.get('BRANDING', {
        'COMPANY_NAME': 'Mosiur AI Engine',
        'TAGLINE': 'Intelligent Server Management Platform',
        'PRIMARY_COLOR': '#4285F4',
        'SECONDARY_COLOR': '#1a1a2e',
        'ACCENT_COLOR': '#00d4ff',
        'LOGO_URL': '',
        'FAVICON_URL': '',
    })


def is_email_allowed(email):
    """Check if an email is allowed to sign in."""
    if allow_all_google_users():
        return True

    allowed_emails = get_allowed_emails()
    if email in allowed_emails:
        return True

    allowed_domains = get_allowed_domains()
    domain = email.split('@')[-1] if '@' in email else ''
    if domain in allowed_domains:
        return True

    return False
