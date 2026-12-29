from django.db import migrations


def name_site(apps, schema_editor):
    """Replace Django's example.com placeholder, which shows up in account emails."""
    Site = apps.get_model('sites', 'Site')
    Site.objects.filter(domain='example.com').update(name='Lynk', domain='localhost:8000')


class Migration(migrations.Migration):
    dependencies = [('sites', '0002_alter_domain_unique')]
    operations = [migrations.RunPython(name_site, migrations.RunPython.noop)]
