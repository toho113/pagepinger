from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404
from .models import Query
from .forms import QueryForm

def query_list(request):
    queries = Query.objects.all().order_by('-created_at')
    form = QueryForm()
    return render(request, 'monitor/query_list.html', {'queries': queries, 'form': form})

def add_query(request):
    if request.method == 'POST':
        form = QueryForm(request.POST)
        if form.is_valid():
            query = form.save()
            # Return a partial template with the new query
            return render(request, 'monitor/partials/query_row.html', {'query': query})
    # Handle invalid form
    return HttpResponse(status=404)


def delete_query(request, pk):
    query = get_object_or_404(Query, pk=pk)
    if request.method == 'DELETE':
        query.delete()
        return HttpResponse(status=200)
    return HttpResponse(status=405) # Method not allowed


def toggle_query_active(request, pk):
    query = get_object_or_404(Query, pk=pk)
    if request.method == 'POST':
        query.is_active = not query.is_active
        query.save()
        return render(request, 'monitor/partials/query_row.html', {'query': query})
    return HttpResponse(status=405)
