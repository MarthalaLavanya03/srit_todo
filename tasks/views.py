from django.contrib import messages
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404, redirect, render

from .forms import TaskForm
from .models import Task


def task_list(request):
    tasks = Task.objects.order_by("completed", "due_date", "-id")
    return render(
        request,
        "tasks/task_list.html",
        {
            "tasks": tasks,
            "form": TaskForm(),
            "total_count": Task.objects.count(),
            "completed_count": Task.objects.filter(completed=True).count(),
            "pending_count": Task.objects.filter(completed=False).count(),
            "today": timezone.localdate(),
        },
    )


def task_create(request):
    if request.method != "POST":
        return redirect("task_list")

    form = TaskForm(request.POST)
    if form.is_valid():
        form.save()
        messages.success(request, "Your task was created.")
        return redirect("task_list")

    tasks = Task.objects.order_by("completed", "due_date", "-id")
    return render(
        request,
        "tasks/task_list.html",
        {
            "tasks": tasks,
            "form": form,
            "total_count": Task.objects.count(),
            "completed_count": Task.objects.filter(completed=True).count(),
            "pending_count": Task.objects.filter(completed=False).count(),
            "today": timezone.localdate(),
        },
        status=400,
    )


def task_update(request, pk):
    task = get_object_or_404(Task, pk=pk)
    form = TaskForm(request.POST or None, instance=task)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your changes were saved.")
        return redirect("task_list")

    return render(
        request,
        "tasks/task_form.html",
        {"form": form, "task": task},
    )


@require_POST
def task_toggle(request, pk):
    task = get_object_or_404(Task, pk=pk)
    task.completed = not task.completed
    task.save(update_fields=["completed"])
    messages.success(
        request,
        "Task marked as complete." if task.completed else "Task marked as active.",
    )
    return redirect("task_list")


def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.method == "POST":
        task.delete()
        messages.success(request, "Task deleted successfully.")
        return redirect("task_list")

    return render(request, "tasks/task_confirm_delete.html", {"task": task})
