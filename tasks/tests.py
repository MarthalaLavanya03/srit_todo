from django.test import TestCase
from django.urls import reverse

from .models import Task


class TaskCreateViewTests(TestCase):
    def test_post_creates_task_and_redirects(self):
        response = self.client.post(
            reverse("task_create"),
            {
                "title": "Finish project",
                "description": "Complete the Django app",
                "priority": "high",
                "due_date": "2026-12-20",
            },
        )

        self.assertRedirects(response, reverse("task_list"))
        self.assertEqual(Task.objects.count(), 1)
        task = Task.objects.get()
        self.assertEqual(task.title, "Finish project")
        self.assertEqual(task.priority, "high")


class TaskDeleteViewTests(TestCase):
    def setUp(self):
        self.task = Task.objects.create(title="Remove this task")
        self.url = reverse("task_delete", args=[self.task.pk])

    def test_get_displays_confirmation_without_deleting(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Remove this task")
        self.assertTrue(Task.objects.filter(pk=self.task.pk).exists())

    def test_post_deletes_task_and_redirects(self):
        response = self.client.post(self.url)

        self.assertRedirects(response, reverse("task_list"))
        self.assertFalse(Task.objects.filter(pk=self.task.pk).exists())


class TaskBoardTests(TestCase):
    def setUp(self):
        self.task = Task.objects.create(
            title="Prepare presentation",
            description="Review the slides",
            priority="high",
        )

    def test_homepage_shows_tasks_and_summary(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Prepare presentation")
        self.assertContains(response, "STILL TO DO")

    def test_post_updates_task(self):
        response = self.client.post(
            reverse("task_update", args=[self.task.pk]),
            {
                "title": "Present project",
                "description": "Final slides",
                "priority": "medium",
                "due_date": "",
            },
        )

        self.assertRedirects(response, reverse("task_list"))
        self.task.refresh_from_db()
        self.assertEqual(self.task.title, "Present project")
        self.assertEqual(self.task.priority, "medium")

    def test_post_toggles_completion(self):
        response = self.client.post(reverse("task_toggle", args=[self.task.pk]))

        self.assertRedirects(response, reverse("task_list"))
        self.task.refresh_from_db()
        self.assertTrue(self.task.completed)

    def test_get_cannot_toggle_completion(self):
        response = self.client.get(reverse("task_toggle", args=[self.task.pk]))

        self.assertEqual(response.status_code, 405)
        self.task.refresh_from_db()
        self.assertFalse(self.task.completed)
