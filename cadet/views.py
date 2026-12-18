from django.shortcuts import get_object_or_404, render
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.core.serializers import serialize
from cadet.functions import getJSObjectsFromQSet
from django import template

from .models import Group, Cadet, Subject, Lesson, Mark, Rank

# like var_dump()
# from inspect import getmembers
# from pprint import pprint

def index(request):
    first = request.GET.get('f')
    if first is None:
        first = 'subjects'
    if first == 'subjects':
        sPageNum = request.GET.get('page')
        gPageNum = request.GET.get('page2')
    else:
        gPageNum = request.GET.get('page')
        sPageNum = request.GET.get('page2')
    if sPageNum is None:
        sPageNum = 1
    if gPageNum is None:
        gPageNum = 1
    grpPage = Paginator(Group.objects.all().order_by('title'), 10).page(gPageNum)
    subPage = Paginator(Subject.objects.all().order_by('term', 'title'), 10).page(sPageNum)
    return render( request, 'groups/index.html', { 'groups': grpPage, 'subjects': subPage, 's': sPageNum, 'g': gPageNum })

def group(request, group_id):
    sort = request.GET.get('sort')
    if sort is None:
        sort = 'lastname'
    cadets = Cadet.objects.prefetch_related('rank').filter(group_id=group_id).order_by(sort, 'lastname', 'firstname')
    if sort[0] == '-':
        sort = sort[1:]
        order = ''
    else:
        sort = '-' + sort
        order = '-'
    pageNum = request.GET.get('page')
    if pageNum is None:
        pageNum = 1
    subjects = Paginator(Subject.objects.prefetch_related('groups').filter(groups__id=group_id).order_by('term', 'title'), 10).page(pageNum)
    return render( request, 'groups/group.html', {'group': get_object_or_404(Group, pk=group_id), 'cadets': cadets, 'subjects': subjects, 'sort': sort, 'order': order })

def cadets(request):
    pageNum = request.GET.get('page')
    if pageNum is None:
        pageNum = 1
    sort = request.GET.get('sort')
    if sort is None:
        sort = 'lastname'
    cadetPage = Paginator(Cadet.objects.prefetch_related('group', 'rank').all().order_by(sort, 'lastname', 'firstname'), 10).page(pageNum)
    if sort[0] == '-':
        order = ''
    else:
        order = '-'
    return render( request, 'cadets/index.html', { 'cadets': cadetPage, 'groups': Group.objects.all(), 'sort': sort, 'order': order })

def cadet(request, cadet_id):
    return render( request, 'cadets/cadet.html', { 'cadet': get_object_or_404(Cadet, pk=cadet_id) })

def subjects(request):
    pageNum = request.GET.get('page')
    if pageNum is None:
        pageNum = 1
    subjects = Paginator(Subject.objects.prefetch_related('groups').all().order_by('term', 'title'), 10).page(pageNum)
    return render( request, 'subjects/index.html', { 'subjects': subjects })

def subject(request, subject_id):
    return render( request, 'subjects/subject.html', { 'subject': Subject.objects.get(pk=subject_id), "lessons": Lesson.objects.filter(subject_id=subject_id) })

def subject_group(request, group_id, subject_id):
    cadets = Cadet.objects.prefetch_related('rank').filter(group_id=group_id).order_by('lastname', 'firstname')
    lessons = Lesson.objects.filter(subject_id=subject_id)
    marks = Mark.objects.filter(lesson_id__in=lessons, cadet_id__in=cadets)
    return render( request, 'subjects/subject_group.html', { 'subject': Subject.objects.get(pk=subject_id), 'cadets': cadets, 'lessons': lessons, 'marks': marks })

def subject_group_ps(request, group_id, subject_id):
    subject = Subject.objects.get(pk=subject_id)
    return render( request, 'subjects/subject_group_ps.html', { 'subject': subject, 'journal': subject.getJournal(group_id) })

def subject_group_sql(request, group_id, subject_id):
    subject = Subject.objects.get(pk=subject_id)
    journal = subject.getJournalSql(group_id)
    count = Lesson.objects.filter(subject_id=subject_id).count()
    choises = Lesson.TYPE_OF_ACT_CHOICES
    return render( request, 'subjects/subject_group_sql.html', { 'subject': subject, 'journal': journal, 'count': count, 'choises': choises })

#Rest Api routes
def index_api(request):
    return render( request, 'api/index.html')

def groups_api(request):
    groups = Group.objects.all()
    data = serialize('json', groups)
    return JsonResponse(data, safe=False)

def subjects_api(request):
    subjects = Subject.objects.all()
    data = serialize('json', subjects)
    return JsonResponse(data, safe=False)

def cadets_api(request):
    cadetJson = serialize('json', Cadet.objects.all())
    groupJson = getJSObjectsFromQSet( Group.objects.exclude(cadet=None), Group )
    ranksJson = getJSObjectsFromQSet( Rank.objects.exclude(cadet=None), Rank )
    template = {'container': '<div class="row"><div class="col"><h1>Курсанти</h1><table class="table table-striped"><thead><tr><th scope="col">Військове звання</th><th scope="col">Прізвище, ім&apos;я</th><th scope="col">Дата народження</th><th scope="col">Група</th></tr></thead><tbody>${ content }</tbody></table></div></div>', 'cadet': '<tr><td>${ cadet.rank.title }</td><td>${ cadet.fields.lastname } ${ cadet.fields.firstname }</td><td>${ cadet.fields.birthdate }</td><td><a class="text-decoration-none" href="#">${ cadet.group.title }</a></td></tr>'}
    data = {'cadets': cadetJson, 'groups': groupJson, 'ranks': ranksJson, 'template': template}
    return JsonResponse(data, safe=False)




