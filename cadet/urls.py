from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='groups'),

    path('<int:group_id>/', views.group, name='group'),

#    path('group/<int:subject_id>/<int:group_id>/', views.group-subject, name='group-subject'),

    path('cadet/', views.cadets, name='cadets'),

    path('cadet/<int:cadet_id>/', views.cadet, name='cadet'),

    path('subject/<int:subject_id>/', views.subject, name='subject'),

    path('subject/<int:group_id>/<int:subject_id>/', views.subject_group, name='subject_group'),

    path('subject-ps/<int:group_id>/<int:subject_id>/', views.subject_group_ps, name='subject_group_ps'),

    path('subject-sql/<int:group_id>/<int:subject_id>/', views.subject_group_sql, name='subject_group_sql'),

    path('subject/', views.subjects, name='subjects'),

    path('api/', views.index_api, name='index_api'),

    path('api/groups', views.groups_api),

    path('api/subjects', views.subjects_api),

    path('api/cadets', views.cadets_api),
]
