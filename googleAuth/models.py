from django.db import models


class GoogleAuthUser(models.Model):
    """Maps Google accounts to CyberPanel admin users."""
    google_email = models.EmailField(unique=True, db_index=True)
    google_name = models.CharField(max_length=255, blank=True, default='')
    google_picture = models.URLField(max_length=500, blank=True, default='')
    google_sub = models.CharField(max_length=255, unique=True, help_text='Google unique user ID')
    cyberpanel_user = models.CharField(max_length=50, default='admin',
                                       help_text='CyberPanel username to authenticate as')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'google_auth_users'
        verbose_name = 'Google Auth User'
        verbose_name_plural = 'Google Auth Users'

    def __str__(self):
        return f'{self.google_email} -> {self.cyberpanel_user}'
