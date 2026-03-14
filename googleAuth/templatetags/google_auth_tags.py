from django import template
from googleAuth.google_config import get_branding

register = template.Library()


@register.simple_tag
def branding_name():
    branding = get_branding()
    return branding.get('COMPANY_NAME', 'Mosiur AI Engine')


@register.simple_tag
def branding_tagline():
    branding = get_branding()
    return branding.get('TAGLINE', 'Intelligent Server Management Platform')


@register.simple_tag
def branding_color(color_name):
    branding = get_branding()
    colors = {
        'primary': branding.get('PRIMARY_COLOR', '#4285F4'),
        'secondary': branding.get('SECONDARY_COLOR', '#1a1a2e'),
        'accent': branding.get('ACCENT_COLOR', '#00d4ff'),
    }
    return colors.get(color_name, '#4285F4')
