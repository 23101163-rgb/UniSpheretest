from django.test import TestCase, Client
from django.urls import reverse
from datetime import date, time, timedelta

from accounts.models import User
from .models import Event, EventRegistration
from .forms import EventForm


# ─── Helper: creates users & events quickly ─────────────────────────
class BaseEventTestCase(TestCase):
    """Shared setup for all event tests."""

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

        # ----- Events -----
        self.upcoming_event = Event.objects.create(
            title='AI Workshop',
            description='Learn about AI',
            event_type='workshop',
            organizer_category='club',
            date=date.today() + timedelta(days=7),
            time=time(10, 0),
            venue='Room 101',
            created_by=self.teacher,
        )
        self.today_event = Event.objects.create(
            title='Hackathon Today',
            description='Code all day',
            event_type='hackathon',
            organizer_category='non_club',
            date=date.today(),
            time=time(9, 0),
            venue='Lab 202',
            created_by=self.admin_user,
        )
        self.past_event = Event.objects.create(
            title='Old Seminar',
            description='Already happened',
            event_type='seminar',
            organizer_category='club',
            date=date.today() - timedelta(days=5),
            time=time(14, 0),
            venue='Auditorium',
            created_by=self.teacher,
        )

        self.client = Client()


# ═══════════════════════════════════════════════════════════════════
#  1. MODEL TESTS
# ═══════════════════════════════════════════════════════════════════
class EventModelTest(BaseEventTestCase):

    # --- __str__ ---
    def test_event_str(self):
        self.assertEqual(str(self.upcoming_event), 'AI Workshop')

    # --- get_event_status ---
    def test_status_upcoming(self):
        self.assertEqual(self.upcoming_event.get_event_status(), 'upcoming')

    def test_status_ongoing(self):
        self.assertEqual(self.today_event.get_event_status(), 'ongoing')

    def test_status_ended(self):
        self.assertEqual(self.past_event.get_event_status(), 'ended')

    # --- registration_count ---
    def test_registration_count_zero(self):
        self.assertEqual(self.upcoming_event.registration_count(), 0)

    def test_registration_count_after_registering(self):
        EventRegistration.objects.create(event=self.upcoming_event, user=self.student)
        EventRegistration.objects.create(event=self.upcoming_event, user=self.teacher)
        self.assertEqual(self.upcoming_event.registration_count(), 2)

    # --- ordering ---
    def test_default_ordering(self):
        events = list(Event.objects.all())
        # ordering = ['date', 'time', '-created_at']  →  past first, then today, then future
        self.assertEqual(events[0], self.past_event)
        self.assertEqual(events[-1], self.upcoming_event)


class EventRegistrationModelTest(BaseEventTestCase):

    def test_registration_str(self):
        reg = EventRegistration.objects.create(event=self.upcoming_event, user=self.student)
        self.assertIn('student1', str(reg))
        self.assertIn('AI Workshop', str(reg))

    def test_unique_together_prevents_duplicate(self):
        EventRegistration.objects.create(event=self.upcoming_event, user=self.student)
        with self.assertRaises(Exception):
            EventRegistration.objects.create(event=self.upcoming_event, user=self.student)


# ═══════════════════════════════════════════════════════════════════
#  2. FORM TESTS
# ═══════════════════════════════════════════════════════════════════
class EventFormTest(TestCase):

    def test_valid_form(self):
        data = {
            'title': 'New Workshop',
            'description': 'Description here',
            'event_type': 'workshop',
            'organizer_category': 'club',
            'date': (date.today() + timedelta(days=3)).isoformat(),
            'time': '10:00',
            'venue': 'Room 303',
            'registration_link': 'https://example.com/register',
        }
        form = EventForm(data=data)
        self.assertTrue(form.is_valid())

    def test_missing_required_fields(self):
        form = EventForm(data={})
        self.assertFalse(form.is_valid())
        for field in ['title', 'description', 'event_type', 'date', 'time', 'venue']:
            self.assertIn(field, form.errors)

    def test_registration_link_optional(self):
        data = {
            'title': 'No-Link Event',
            'description': 'Desc',
            'event_type': 'seminar',
            'organizer_category': 'club',
            'date': (date.today() + timedelta(days=1)).isoformat(),
            'time': '14:00',
            'venue': 'Hall A',
        }
        form = EventForm(data=data)
        self.assertTrue(form.is_valid())


# ═══════════════════════════════════════════════════════════════════
#  3. VIEW TESTS
# ═══════════════════════════════════════════════════════════════════
class EventViewTest(BaseEventTestCase):

    # ---- Login required ----
    def test_list_requires_login(self):
        response = self.client.get(reverse('events:list'))
        self.assertNotEqual(response.status_code, 200)

    # ---- Event List ----
    def test_event_list_authenticated(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('events:list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'events/event_list.html')

    def test_event_list_filter_by_type(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('events:list'), {'type': 'workshop'})
        self.assertEqual(response.status_code, 200)
        events = response.context['events']
        for event in events:
            self.assertEqual(event.event_type, 'workshop')

    def test_event_list_filter_by_organizer(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('events:list'), {'organizer': 'non_club'})
        events = response.context['events']
        for event in events:
            self.assertEqual(event.organizer_category, 'non_club')

    def test_event_list_filter_by_status(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('events:list'), {'status': 'upcoming'})
        events = response.context['events']
        for event in events:
            self.assertEqual(event.get_event_status(), 'upcoming')

    # ---- Event Detail ----
    def test_event_detail(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('events:detail', args=[self.upcoming_event.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'AI Workshop')

    def test_event_detail_shows_not_registered(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('events:detail', args=[self.upcoming_event.pk]))
        self.assertFalse(response.context['is_registered'])

    def test_event_detail_shows_registered(self):
        EventRegistration.objects.create(event=self.upcoming_event, user=self.student)
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('events:detail', args=[self.upcoming_event.pk]))
        self.assertTrue(response.context['is_registered'])

    def test_event_detail_404_invalid_pk(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('events:detail', args=[9999]))
        self.assertEqual(response.status_code, 404)

    # ---- Event Create ----
    def test_student_cannot_create_event(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('events:create'))
        self.assertRedirects(response, reverse('events:list'))

    def test_teacher_can_access_create_form(self):
        self.client.login(username='teacher1', password='testpass123')
        response = self.client.get(reverse('events:create'))
        self.assertEqual(response.status_code, 200)

    def test_admin_can_access_create_form(self):
        self.client.login(username='admin1', password='testpass123')
        response = self.client.get(reverse('events:create'))
        self.assertEqual(response.status_code, 200)

    def test_teacher_creates_event_post(self):
        self.client.login(username='teacher1', password='testpass123')
        data = {
            'title': 'New Seminar',
            'description': 'Test description',
            'event_type': 'seminar',
            'organizer_category': 'club',
            'date': (date.today() + timedelta(days=10)).isoformat(),
            'time': '11:00',
            'venue': 'Room 500',
        }
        response = self.client.post(reverse('events:create'), data)
        self.assertEqual(Event.objects.filter(title='New Seminar').count(), 1)
        new_event = Event.objects.get(title='New Seminar')
        self.assertEqual(new_event.created_by, self.teacher)
        self.assertRedirects(response, reverse('events:detail', args=[new_event.pk]))

    def test_create_event_invalid_data(self):
        self.client.login(username='teacher1', password='testpass123')
        response = self.client.post(reverse('events:create'), {})
        self.assertEqual(response.status_code, 200)  # re-renders form with errors
        self.assertFalse(response.context['form'].is_valid())

    # ---- Event Register / Unregister (toggle) ----
    def test_register_for_event(self):
        self.client.login(username='student1', password='testpass123')
        response = self.client.get(reverse('events:register', args=[self.upcoming_event.pk]))
        self.assertRedirects(response, reverse('events:detail', args=[self.upcoming_event.pk]))
        self.assertTrue(
            EventRegistration.objects.filter(event=self.upcoming_event, user=self.student).exists()
        )

    def test_unregister_from_event(self):
        EventRegistration.objects.create(event=self.upcoming_event, user=self.student)
        self.client.login(username='student1', password='testpass123')
        self.client.get(reverse('events:register', args=[self.upcoming_event.pk]))
        self.assertFalse(
            EventRegistration.objects.filter(event=self.upcoming_event, user=self.student).exists()
        )

    def test_register_toggle_twice_returns_to_registered(self):
        self.client.login(username='student1', password='testpass123')
        url = reverse('events:register', args=[self.upcoming_event.pk])
        self.client.get(url)  # register
        self.client.get(url)  # unregister
        self.client.get(url)  # register again
        self.assertTrue(
            EventRegistration.objects.filter(event=self.upcoming_event, user=self.student).exists()
        )