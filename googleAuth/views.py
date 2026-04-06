import json
import hashlib
import os
import logging
import requests

from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_GET

from .google_config import (
    get_google_client_id,
    get_google_client_secret,
    get_google_redirect_uri,
    get_branding,
    is_email_allowed,
    get_config,
)
from .models import GoogleAuthUser

logger = logging.getLogger('CyberCP')

GOOGLE_AUTH_URL = 'https://accounts.google.com/o/oauth2/v2/auth'
GOOGLE_TOKEN_URL = 'https://oauth2.googleapis.com/token'
GOOGLE_USERINFO_URL = 'https://www.googleapis.com/oauth2/v3/userinfo'
GOOGLE_SCOPES = 'openid email profile'


def _generate_state_token(session_key):
    """Generate a CSRF-like state token for OAuth flow."""
    random_bytes = os.urandom(32)
    state = hashlib.sha256(random_bytes).hexdigest()
    return state


def google_login_page(request):
    """Render the custom branded Google Sign-In login page."""
    branding = get_branding()
    client_id = get_google_client_id()

    if not client_id or client_id == 'YOUR_GOOGLE_CLIENT_ID_HERE':
        return render(request, 'googleAuth/login.html', {
            'branding': branding,
            'error': 'Google OAuth is not configured. Please update config.json with your Google API credentials.',
            'configured': False,
        })

    return render(request, 'googleAuth/login.html', {
        'branding': branding,
        'configured': True,
        'google_client_id': client_id,
    })


@require_GET
def google_auth_redirect(request):
    """Redirect user to Google's OAuth 2.0 consent screen."""
    client_id = get_google_client_id()
    redirect_uri = get_google_redirect_uri()

    if not client_id or not redirect_uri:
        return redirect('/google/?error=not_configured')

    state = _generate_state_token(request.session.session_key)
    request.session['google_oauth_state'] = state

    params = {
        'client_id': client_id,
        'redirect_uri': redirect_uri,
        'response_type': 'code',
        'scope': GOOGLE_SCOPES,
        'state': state,
        'access_type': 'offline',
        'prompt': 'select_account',
    }

    query_string = '&'.join(f'{k}={requests.utils.quote(str(v))}' for k, v in params.items())
    auth_url = f'{GOOGLE_AUTH_URL}?{query_string}'

    return redirect(auth_url)


def google_auth_callback(request):
    """Handle the OAuth 2.0 callback from Google."""
    error = request.GET.get('error')
    if error:
        logger.warning(f'Google OAuth error: {error}')
        return redirect(f'/google/login?error={error}')

    code = request.GET.get('code')
    state = request.GET.get('state')

    if not code:
        return redirect('/google/login?error=no_code')

    # Verify state token
    stored_state = request.session.get('google_oauth_state')
    if not state or state != stored_state:
        logger.warning('Google OAuth state mismatch')
        return redirect('/google/login?error=state_mismatch')

    # Clear the state token
    request.session.pop('google_oauth_state', None)

    # Exchange authorization code for tokens
    try:
        token_data = _exchange_code_for_tokens(code)
    except Exception as e:
        logger.error(f'Failed to exchange Google auth code: {e}')
        return redirect('/google/login?error=token_exchange_failed')

    access_token = token_data.get('access_token')
    if not access_token:
        return redirect('/google/login?error=no_access_token')

    # Get user info from Google
    try:
        user_info = _get_google_user_info(access_token)
    except Exception as e:
        logger.error(f'Failed to get Google user info: {e}')
        return redirect('/google/login?error=userinfo_failed')

    email = user_info.get('email', '')
    name = user_info.get('name', '')
    picture = user_info.get('picture', '')
    sub = user_info.get('sub', '')

    if not email:
        return redirect('/google/login?error=no_email')

    # Check if email is allowed
    if not is_email_allowed(email):
        logger.warning(f'Unauthorized Google login attempt: {email}')
        return redirect(f'/google/login?error=unauthorized&email={email}')

    # Create or update the Google auth user record
    config = get_config()
    default_user = config.get('DEFAULT_ADMIN_USER', 'admin')

    google_user, created = GoogleAuthUser.objects.update_or_create(
        google_sub=sub,
        defaults={
            'google_email': email,
            'google_name': name,
            'google_picture': picture,
            'cyberpanel_user': default_user,
        }
    )

    if not google_user.is_active:
        return redirect('/google/login?error=account_disabled')

    # Authenticate with CyberPanel session
    _authenticate_cyberpanel_session(request, google_user)

    logger.info(f'Google login successful: {email} -> {google_user.cyberpanel_user}')
    return redirect('/index')


def _exchange_code_for_tokens(code):
    """Exchange the authorization code for access and refresh tokens."""
    data = {
        'code': code,
        'client_id': get_google_client_id(),
        'client_secret': get_google_client_secret(),
        'redirect_uri': get_google_redirect_uri(),
        'grant_type': 'authorization_code',
    }

    response = requests.post(GOOGLE_TOKEN_URL, data=data, timeout=10)
    response.raise_for_status()
    return response.json()


def _get_google_user_info(access_token):
    """Fetch user profile information from Google."""
    headers = {'Authorization': f'Bearer {access_token}'}
    response = requests.get(GOOGLE_USERINFO_URL, headers=headers, timeout=10)
    response.raise_for_status()
    return response.json()


def _authenticate_cyberpanel_session(request, google_user):
    """Set up the CyberPanel session for the authenticated user."""
    # CyberPanel uses custom session-based authentication
    request.session['login'] = True
    request.session['user'] = google_user.cyberpanel_user
    request.session['loginStatus'] = 1
    request.session['google_authenticated'] = True
    request.session['google_email'] = google_user.google_email
    request.session['google_name'] = google_user.google_name
    request.session['google_picture'] = google_user.google_picture


def google_logout(request):
    """Log out the user and redirect to the login page."""
    request.session.flush()
    return redirect('/google/login')


@require_GET
def auth_status(request):
    """Return authentication status as JSON."""
    is_authenticated = request.session.get('login', False)
    data = {
        'authenticated': is_authenticated,
        'google_authenticated': request.session.get('google_authenticated', False),
    }
    if is_authenticated:
        data['user'] = request.session.get('user', '')
        data['google_email'] = request.session.get('google_email', '')
        data['google_name'] = request.session.get('google_name', '')
    return JsonResponse(data)
