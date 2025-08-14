from django.http import HttpResponse, QueryDict
from django.shortcuts import render, get_object_or_404
from .models import Query
from .forms import QueryForm
from django.contrib.auth.decorators import login_required

def query_list(request):
    queries = Query.objects.all().order_by('-created_at')
    form = QueryForm()
    return render(request, 'monitor/query_list.html', {'queries': queries, 'form': form})

@login_required
def add_query(request):
    if request.method == 'POST':
        form = QueryForm(request.POST)
        if form.is_valid():
            query = form.save()
            # Return a partial template with the new query
            return render(request, 'monitor/partials/query_row.html', {'query': query})
    # Handle invalid form
    return HttpResponse(status=404)

from django.http import HttpResponse, QueryDict

@login_required
def edit_query(request, pk):
    query = get_object_or_404(Query, pk=pk)
    if request.method == 'PUT':
        data = QueryDict(request.body).dict()
        form = QueryForm(data, instance=query)
        if form.is_valid():
            query = form.save()
            return render(request, 'monitor/partials/query_row.html', {'query': query})
    else:
        form = QueryForm(instance=query)
    return render(request, 'monitor/partials/edit_query_form.html', {'form': form, 'query': query})


@login_required
def delete_query(request, pk):
    query = get_object_or_404(Query, pk=pk)
    if request.method == 'DELETE':
        query.delete()
        return HttpResponse(status=200)
    return HttpResponse(status=405) # Method not allowed


@login_required
def toggle_query_active(request, pk):
    query = get_object_or_404(Query, pk=pk)
    if request.method == 'POST':
        query.is_active = not query.is_active
        query.save()
        return render(request, 'monitor/partials/query_row.html', {'query': query})
    return HttpResponse(status=405)


@login_required
def get_query_row(request, pk):
    query = get_object_or_404(Query, pk=pk)
    return render(request, 'monitor/partials/query_row.html', {'query': query})

