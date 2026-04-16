from django.test import TestCase, Client
from django.urls import reverse
from datetime import date, timedelta

from accounts.models import User
from .models import JobListing, JobBookmark
from .forms import JobListingForm


# ─── Helper: creates users & jobs quickly ────────────────────────────
class BaseJobTestCase(TestCase):
    """Shared setup for all job tests."""

    def setUp(self):
        # ----- Users -----
        self.student = User.objects.create_user(
            username='student1', password='testpass123',
            role='student', university_id='STU001'
        )
        self.teacher = User.objects.create_user(
            username='teacher1', password='testpass123',
            role='teacher', university_id='TEA001'
        )
        self.admin_user = User.objects.create_user(
            username='admin1', password='testpass123',
            role='admin', university_id='ADM001'
        )

        # ----- Jobs -----
        self.verified_job = JobListing.objects.create(
            title='Python Developer',
            company_name='TechCorp',
            job_type='job',
            description='Build Django apps',
            required_skills='Python, Django, REST API',
            eligibility='CSE graduates',
            salary_range='40k-60k BDT',
            application_deadline=date.today() + timedelta(days=30),
            application_link='https://techcorp.com/apply',
            posted_by=self.teacher,
            is_verified=True,
        )
        self.unverified_job = JobListing.objects.create(
            title='Frontend Intern',
            company_name='WebStudio',
            job_type='internship',
            description='React internship',
            required_skills='React, JavaScript',
            application_deadline=date.today() + timedelta(days=15),
            application_link='https://webstudio.com/intern',
            posted_by=self.student,
            is_verified=False,
        )

        self.client = Client()


# ═══════════════════════════════════════════════════════════════════
#  1. MODEL TESTS
# ═══════════════════════════════════════════════════════════════════
class JobListingModelTest(BaseJobTestCase):

    # --- __str__ ---
    def test_job_str(self):
        self.assertEqual(str(self.verified_job), 'Python Developer at TechCorp')

    # --- default values ---
    def test_default_is_verified_false(self):
        job = JobListing.objects.create(
            title='Test Job',
            company_name='TestCo',
            job_type='job',
            description='desc',
            required_skills='skill',
            application_deadline=date.today() + timedelta(days=5),
            application_link='https://test.com',
            posted_by=self.student,
        )
        self.assertFalse(job.is_verified)

    # --- ordering ---
    def test_ordering_newest_first(self):
        jobs = list(JobListing.objects.all())
        # ordering = ['-created_at']  →  most recent first
        self.assertEqual(jobs[0], self.unverified_job)
        self.assertEqual(jobs[1], self.verified_job)


class JobBookmarkModelTest(BaseJobTestCase):

    def test_bookmark_creation(self):
        bm = JobBookmark.objects.create(user=self.student, job=self.verified_job)
        self.assertEqual(bm.user, self.student)
        self.assertEqual(bm.job, self.verified_job)

    def test_unique_together_prevents_duplicate_bookmark(self):
        JobBookmark.objects.create(user=self.student, job=self.verified_job)
        with self.assertRaises(Exception):
            JobBookmark.objects.create(user=self.student, job=self.verified_job)


# ═══════════════════════════════════════════════════════════════════
#  2. FORM TESTS
# ═══════════════════════════════════════════════════════════════════
class JobListingFormTest(TestCase):

    def test_valid_form(self):
        data = {
            'title': 'Data Analyst',
            'company_name': 'DataCo',
            'job_type': 'job',
            'description': 'Analyze data',
            'required_skills': 'SQL, Python',
            'eligibility': 'Any department',
            'salary_range': '30k-50k',
            'application_deadline': (date.today() + timedelta(days=20)).isoformat(),
            'application_link': 'https://dataco.com/apply',
        }
        form = JobListingForm(data=data)
        self.assertTrue(form.is_valid())

    def test_missing_required_fields(self):
        form = JobListingForm(data={})
        self.assertFalse(form.is_valid())
        for field in ['title', 'company_name', 'job_type', 'description',
                      'required_skills', 'application_deadline', 'application_link']:
            self.assertIn(field, form.errors)

    def test_optional_fields_can_be_blank(self):
        data = {
            'title': 'Backend Dev',
            'company_name': 'StartupX',
            'job_type': 'internship',
            'description': 'Backend work',
            'required_skills': 'Node.js',
            'application_deadline': (date.today() + timedelta(days=10)).isoformat(),
            'application_link': 'https://startupx.com',
            # eligibility and salary_range are blank
        }
        form = JobListingForm(data=data)
        self.assertTrue(form.is_valid())

    def test_invalid_application_link(self):
        data = {
            'title': 'Tester',
            'company_name': 'QA Inc',
            'job_type': 'job',
            'description': 'Testing',
            'required_skills': 'Selenium',
            'application_deadline': (date.today() + timedelta(days=5)).isoformat(),
            'application_link': 'not-a-url',
        }
        form = JobListingForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn('application_link', form.errors)


# ═══════════════════════════════════════════════════════════════════
#  3. VIEW TESTS
# ═══════════════════════════════════════════════════════════════════
class JobViewTest(BaseJobTestCase):

    # ---- Login required ----
    def test_list_requires_login(self):
        response = self.client.get(reverse('jobs:list'))
        self.assertNotEqual(response.status_code, 200)

    # ---- Job List (only verified jobs) ----
    def test_job_list_shows_only_verified(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('jobs:list'))
        self.assertEqual(response.status_code, 200)
        jobs = response.context['jobs']
        for job in jobs:
            self.assertTrue(job.is_verified)

    def test_job_list_search_by_title(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('jobs:list'), {'q': 'Python'})
        jobs = response.context['jobs']
        self.assertEqual(jobs.count(), 1)
        self.assertEqual(jobs.first().title, 'Python Developer')

    def test_job_list_search_by_skill(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('jobs:list'), {'q': 'Django'})
        jobs = response.context['jobs']
        self.assertEqual(jobs.count(), 1)

    def test_job_list_search_no_results(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('jobs:list'), {'q': 'Nonexistent'})
        jobs = response.context['jobs']
        self.assertEqual(jobs.count(), 0)

    def test_job_list_filter_by_type(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('jobs:list'), {'type': 'job'})
        jobs = response.context['jobs']
        for job in jobs:
            self.assertEqual(job.job_type, 'job')

    # ---- Job Detail ----
    def test_job_detail(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('jobs:detail', args=[self.verified_job.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Python Developer')

    def test_job_detail_shows_bookmark_status(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('jobs:detail', args=[self.verified_job.pk]))
        self.assertFalse(response.context['is_bookmarked'])

    def test_job_detail_404_invalid_pk(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('jobs:detail', args=[9999]))
        self.assertEqual(response.status_code, 404)

    # ---- Job Create ----
    def test_student_can_create_job(self):
        self.client.login(username='student1', password='testpass123')
        data = {
            'title': 'Graphic Designer',
            'company_name': 'DesignCo',
            'job_type': 'internship',
            'description': 'Design things',
            'required_skills': 'Figma, Photoshop',
            'application_deadline': (date.today() + timedelta(days=14)).isoformat(),
            'application_link': 'https://designco.com/apply',
        }
        response = self.client.post(reverse('jobs:create'), data)
        self.assertRedirects(response, reverse('jobs:list'))
        job = JobListing.objects.get(title='Graphic Designer')
        self.assertEqual(job.posted_by, self.student)
        self.assertFalse(job.is_verified)  # student posts → not auto-verified

    def test_admin_creates_auto_verified_job(self):
        self.client.login(username='admin1', password='testpass123')
        data = {
            'title': 'DevOps Engineer',
            'company_name': 'CloudInc',
            'job_type': 'job',
            'description': 'Manage infra',
            'required_skills': 'Docker, AWS',
            'application_deadline': (date.today() + timedelta(days=20)).isoformat(),
            'application_link': 'https://cloudinc.com/apply',
        }
        self.client.post(reverse('jobs:create'), data)
        job = JobListing.objects.get(title='DevOps Engineer')
        self.assertTrue(job.is_verified)  # admin posts → auto-verified

    def test_create_job_invalid_data(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.post(reverse('jobs:create'), {})
        self.assertEqual(response.status_code, 200)  # re-renders form

    # ---- Bookmark / Unbookmark (toggle) ----
    def test_bookmark_job(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('jobs:bookmark', args=[self.verified_job.pk]))
        self.assertRedirects(response, reverse('jobs:detail', args=[self.verified_job.pk]))
        self.assertTrue(
            JobBookmark.objects.filter(user=self.student, job=self.verified_job).exists()
        )

    def test_unbookmark_job(self):
        JobBookmark.objects.create(user=self.student, job=self.verified_job)
        self.client.login(username='student1', password='testpass123')
        self.client.get(reverse('jobs:bookmark', args=[self.verified_job.pk]))
        self.assertFalse(
            JobBookmark.objects.filter(user=self.student, job=self.verified_job).exists()
        )

    # ---- My Bookmarks ----
    def test_my_bookmarks_page(self):
        JobBookmark.objects.create(user=self.student, job=self.verified_job)
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('jobs:bookmarks'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['bookmarks'].count(), 1)

    def test_my_bookmarks_empty(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('jobs:bookmarks'))
        self.assertEqual(response.context['bookmarks'].count(), 0)

    # ---- Job Verify (admin only) ----
    def test_admin_can_verify_job(self):
        self.client.login(username='admin1', password='testpass123')
        response = self.client.get(reverse('jobs:verify', args=[self.unverified_job.pk]))
        self.unverified_job.refresh_from_db()
        self.assertTrue(self.unverified_job.is_verified)
        self.assertRedirects(response, reverse('jobs:pending'))

    def test_student_cannot_verify_job(self):
        self.client.login(username='student1', password='testpass123')
        self.client.get(reverse('jobs:verify', args=[self.unverified_job.pk]))
        self.unverified_job.refresh_from_db()
        self.assertFalse(self.unverified_job.is_verified)

    def test_teacher_cannot_verify_job(self):
        self.client.login(username='teacher1', password='testpass123')
        self.client.get(reverse('jobs:verify', args=[self.unverified_job.pk]))
        self.unverified_job.refresh_from_db()
        self.assertFalse(self.unverified_job.is_verified)

    # ---- Pending Jobs (admin only) ----
    def test_admin_can_view_pending_jobs(self):
        self.client.login(username='admin1', password='testpass123')
        response = self.client.get(reverse('jobs:pending'))
        self.assertEqual(response.status_code, 200)
        jobs = response.context['jobs']
        for job in jobs:
            self.assertFalse(job.is_verified)

    def test_student_cannot_view_pending_jobs(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('jobs:pending'))
        self.assertRedirects(response, reverse('jobs:list'))