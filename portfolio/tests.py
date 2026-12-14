"""Regression tests for the public site and the admin CMS.

Run with:  python manage.py test portfolio
"""
import json
import os
import re

from django.contrib.auth.models import User
from django.test import Client, TestCase, override_settings

from . import views
from .models import Project, Skill

ADMIN = '/portfolio-admin/dundi/'
TEST_CODE = 'dundi'

# Tests run with DEBUG=False, where WhiteNoise's manifest storage needs `collectstatic` first.
# Plain storage keeps the tests self-contained.
PLAIN_STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}


@override_settings(PORTFOLIO_ADMIN_CODE=TEST_CODE, STORAGES=PLAIN_STORAGES)
class PublicSiteTests(TestCase):
    def setUp(self):
        views._seed_done = False  # start from a clean seed state for each test
        views.seed()

    def test_public_pages_render_on_a_fresh_database(self):
        client = Client()
        for url in ['/', '/learn/', '/status/', '/resume/', '/projects/compare/', '/robots.txt', '/sitemap.xml']:
            with self.subTest(url=url):
                self.assertEqual(client.get(url).status_code, 200)
        for project in Project.objects.all():
            with self.subTest(project=project.title):
                self.assertEqual(client.get(f'/projects/{project.id}/').status_code, 200)

    def test_seed_runs_once_per_process(self):
        count = Project.objects.count()
        views.seed()
        views.seed()
        self.assertEqual(Project.objects.count(), count)

    def test_home_renders_featured_spreads_and_shelf(self):
        html = Client().get('/').content.decode()
        published = Project.objects.filter(status='published').count()
        self.assertEqual(html.count('data-lib-select='), published)
        self.assertEqual(html.count('data-lib-spread='), published)
        self.assertIn('network-container', html)

    def test_draft_projects_are_hidden_from_visitors(self):
        Project.objects.create(title='Secret Draft', category='X', description='d', technologies='Python',
                               project_category='featured', status='draft')
        self.assertNotIn('Secret Draft', Client().get('/').content.decode())

    def test_contact_form_failure_does_not_leak_traceback(self):
        from unittest import mock
        with mock.patch.object(views, 'send_mail', side_effect=RuntimeError('smtp down')):
            with override_settings(RESEND_API_KEY=None):
                response = Client().post('/', {'contact_form': '1', 'name': 'A', 'email': 'a@b.co',
                                               'subject': 'Hi', 'message': 'Hello', 'website': ''}, follow=True)
        self.assertNotIn('Traceback', response.content.decode())
        self.assertNotIn('Debug 500', response.content.decode())

    def test_ai_endpoint_without_key_returns_generic_503(self):
        from unittest import mock
        with mock.patch.dict('os.environ', {}, clear=False):
            os.environ.pop('GROQ_API_KEY', None)
            response = Client().post('/ai/chat/', json.dumps({'message': 'hi'}), content_type='application/json')
        self.assertEqual(response.status_code, 503)
        self.assertNotIn('Traceback', response.content.decode())

    def test_project_cover_prefers_admin_upload_over_bundled_screenshot(self):
        from portfolio.templatetags.admin_tags import project_cover
        project = Project.objects.get(title__icontains='carrier')
        self.assertIn('Carrierguide', project_cover(project))  # no upload: bundled fallback
        project.project_image = 'projects/uploaded.png'
        self.assertIn('projects/uploaded.png', project_cover(project))  # upload wins


@override_settings(PORTFOLIO_ADMIN_CODE=TEST_CODE, STORAGES=PLAIN_STORAGES)
class AdminTests(TestCase):
    def setUp(self):
        views._seed_done = False
        views.seed()
        self.user = User.objects.create_superuser('admin-test', 'a@test.dev', 'pw-test-123')
        self.client_admin = Client()
        self.client_admin.login(username='admin-test', password='pw-test-123')

    def _project_data(self, **overrides):
        data = dict(title='New Build', category='AI • TEST', description='Desc.', technologies='Python, Django',
                    project_category='featured', status='published', order='5', github_url='', live_url='',
                    overview='', problem='', solution='', key_features='', contribution='', challenges='',
                    results_impact='')
        data.update(overrides)
        return data

    def test_edit_form_uses_selects_for_category_and_status(self):
        pk = Project.objects.first().pk
        html = self.client_admin.get(f'{ADMIN}projects/{pk}/edit/').content.decode()
        self.assertIn('<select name="project_category"', html)
        self.assertIn('<select name="status"', html)

    def test_invalid_category_is_rejected_with_a_visible_error(self):
        project = Project.objects.first()
        original = project.project_category
        response = self.client_admin.post(f'{ADMIN}projects/{project.pk}/edit/', self._project_data(project_category='bogus'))
        project.refresh_from_db()
        self.assertEqual(project.project_category, original)
        self.assertIn('Please correct the errors', response.content.decode())

    def test_publishing_a_draft_makes_it_visible(self):
        response = self.client_admin.post(f'{ADMIN}projects/add/', self._project_data(title='Draft Then Live', status='draft'))
        self.assertEqual(response.status_code, 302)
        project = Project.objects.get(title='Draft Then Live')
        self.assertNotIn('Draft Then Live', Client().get('/').content.decode())
        self.client_admin.post(f'{ADMIN}projects/{project.pk}/edit/', self._project_data(title='Draft Then Live', status='published'))
        self.assertIn('Draft Then Live', Client().get('/').content.decode())

    def test_reorder_requires_csrf_and_rejects_unknown_models(self):
        strict = Client(enforce_csrf_checks=True)
        strict.get(f'{ADMIN}')
        strict.post(f'{ADMIN}', {'username': 'admin-test', 'password': 'pw-test-123',
                                 'csrfmiddlewaretoken': strict.cookies['csrftoken'].value})
        payload = json.dumps([{'id': s.id, 'order': i} for i, s in enumerate(Skill.objects.all())])
        self.assertEqual(strict.post(f'{ADMIN}reorder/Skill/', payload, content_type='application/json').status_code, 403)
        page = strict.get(f'{ADMIN}skills/').content.decode()
        token = re.search(r"'X-CSRFToken': '([^']+)'", page).group(1)
        ok = strict.post(f'{ADMIN}reorder/Skill/', payload, content_type='application/json', HTTP_X_CSRFTOKEN=token)
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(strict.post(f'{ADMIN}reorder/User/', payload, content_type='application/json',
                                     HTTP_X_CSRFTOKEN=token).status_code, 400)

    def test_every_admin_page_loads(self):
        pk = Project.objects.first().pk
        for path in ['dashboard/', 'profile/', 'projects/', 'projects/add/', f'projects/{pk}/edit/', 'skills/',
                     'experience/', 'education/', 'certifications/', 'timeline/', 'resume-center/',
                     'concepts/', 'achievements/', 'status/']:
            with self.subTest(path=path):
                self.assertEqual(self.client_admin.get(ADMIN + path).status_code, 200)
