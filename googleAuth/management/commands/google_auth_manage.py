import json
from django.core.management.base import BaseCommand
from googleAuth.models import GoogleAuthUser
from googleAuth.google_config import load_config, CONFIG_FILE, CYBERPANEL_CONFIG


class Command(BaseCommand):
    help = 'Manage Google Authentication users and settings'

    def add_arguments(self, parser):
        subparsers = parser.add_subparsers(dest='action')

        # List users
        subparsers.add_parser('list', help='List all Google auth users')

        # Add user
        add_parser = subparsers.add_parser('add', help='Add an allowed Google user')
        add_parser.add_argument('--email', required=True, help='Google email address')
        add_parser.add_argument('--cpuser', default='admin', help='CyberPanel username (default: admin)')

        # Remove user
        remove_parser = subparsers.add_parser('remove', help='Remove a Google auth user')
        remove_parser.add_argument('--email', required=True, help='Google email to remove')

        # Allow domain
        domain_parser = subparsers.add_parser('allow-domain', help='Add an allowed email domain')
        domain_parser.add_argument('--domain', required=True, help='Domain to allow (e.g. company.com)')

        # Show config
        subparsers.add_parser('show-config', help='Show current configuration')

    def handle(self, *args, **options):
        action = options.get('action')

        if action == 'list':
            self._list_users()
        elif action == 'add':
            self._add_user(options['email'], options['cpuser'])
        elif action == 'remove':
            self._remove_user(options['email'])
        elif action == 'allow-domain':
            self._allow_domain(options['domain'])
        elif action == 'show-config':
            self._show_config()
        else:
            self.stdout.write(self.style.WARNING('Please specify an action: list, add, remove, allow-domain, show-config'))

    def _list_users(self):
        users = GoogleAuthUser.objects.all()
        if not users:
            self.stdout.write(self.style.WARNING('No Google auth users found.'))
            return

        self.stdout.write(self.style.SUCCESS(f'\nGoogle Auth Users ({users.count()}):'))
        self.stdout.write('-' * 60)
        for user in users:
            status = 'ACTIVE' if user.is_active else 'DISABLED'
            self.stdout.write(f'  {user.google_email} -> {user.cyberpanel_user} [{status}]')
            self.stdout.write(f'    Last login: {user.last_login}')
        self.stdout.write('')

    def _add_user(self, email, cpuser):
        config = load_config()
        allowed = config.get('ALLOWED_EMAILS', [])
        if email not in allowed:
            allowed.append(email)
            config['ALLOWED_EMAILS'] = allowed
            self._save_config(config)
        self.stdout.write(self.style.SUCCESS(f'Added {email} (CyberPanel user: {cpuser}) to allowed users.'))

    def _remove_user(self, email):
        config = load_config()
        allowed = config.get('ALLOWED_EMAILS', [])
        if email in allowed:
            allowed.remove(email)
            config['ALLOWED_EMAILS'] = allowed
            self._save_config(config)

        deleted, _ = GoogleAuthUser.objects.filter(google_email=email).delete()
        self.stdout.write(self.style.SUCCESS(f'Removed {email}. Database records deleted: {deleted}'))

    def _allow_domain(self, domain):
        config = load_config()
        domains = config.get('ALLOWED_DOMAINS', [])
        if domain not in domains:
            domains.append(domain)
            config['ALLOWED_DOMAINS'] = domains
            self._save_config(config)
        self.stdout.write(self.style.SUCCESS(f'Domain {domain} added to allowed domains.'))

    def _show_config(self):
        config = load_config()
        safe_config = dict(config)
        if 'GOOGLE_CLIENT_SECRET' in safe_config:
            secret = safe_config['GOOGLE_CLIENT_SECRET']
            if len(secret) > 8:
                safe_config['GOOGLE_CLIENT_SECRET'] = secret[:4] + '****' + secret[-4:]
        self.stdout.write(json.dumps(safe_config, indent=2))

    def _save_config(self, config):
        import os
        config_path = CYBERPANEL_CONFIG if os.path.exists(CYBERPANEL_CONFIG) else CONFIG_FILE
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=4)
