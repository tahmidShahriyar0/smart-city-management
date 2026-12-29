from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import IncidentForm
from .models import Incident


@login_required
def incident_list(request):
    incidents = Incident.objects.select_related("reported_by").order_by("-created_at")
    context = {
        "incidents": incidents,
        "can_add": request.user.has_perm("incidents.add_incident"),
        "can_change": request.user.has_perm("incidents.change_incident"),
        "can_delete": request.user.has_perm("incidents.delete_incident"),
    }
    return render(request, "incidents/incident_list.html", context)


@login_required
@permission_required("incidents.add_incident", raise_exception=True)
def incident_create(request):
    if request.method == "POST":
        form = IncidentForm(request.POST)
        if form.is_valid():
            incident = form.save(commit=False)
            incident.reported_by = request.user
            incident.save()
            return redirect("incident_list")
    else:
        form = IncidentForm()
    return render(request, "incidents/incident_form.html", {"form": form, "action": "Create"})


@login_required
@permission_required("incidents.change_incident", raise_exception=True)
def incident_update(request, pk):
    incident = get_object_or_404(Incident, pk=pk)
    if request.method == "POST":
        form = IncidentForm(request.POST, instance=incident)
        if form.is_valid():
            form.save()
            return redirect("incident_list")
    else:
        form = IncidentForm(instance=incident)
    return render(request, "incidents/incident_form.html", {"form": form, "action": "Update"})


@login_required
@permission_required("incidents.delete_incident", raise_exception=True)
def incident_delete(request, pk):
    incident = get_object_or_404(Incident, pk=pk)
    if request.method == "POST":
        incident.delete()
        return redirect("incident_list")
    return render(request, "incidents/incident_confirm_delete.html", {"incident": incident})