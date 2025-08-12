from django.shortcuts import render
from .models import Query

def query_list(request):
    queries = Query.objects.all()
    return render(request, 'monitor/query_list.html', {'queries': queries})