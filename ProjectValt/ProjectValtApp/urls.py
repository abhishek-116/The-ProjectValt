from django.urls import path
from .import views
from django.conf import settings
from django.conf.urls.static import static


urlpatterns=[
    path('',views.CombinedView.as_view(),name='CombinedView'),
    # path('hello',views.hello.as_view(),name='hello'),
    path('project-upload',views.upload_form,name='upload_form'),
    # path('p',views.TrendingProjectView.as_view(),name='TrendingProjectView'),
    # path('d',views.DomianListView.as_view(),name='DomianListView'),
    # path('a',views.CombinedView.as_view(),name='ProjectListView'),
    path('register_with_domain/<int:domain_id>/',views.register_with_domain,name='register_with_domain'),
    path('ab',views.search,name='search'),
    path('extract_content/<int:report_id>/', views.extract_pdf_content_by_report_id, name='extract_content'),
    # path('summarize/<int:report_id>/',views.summarize_view,name='summarize_view'), ################   llm
    path('all-project',views.ProjectListView.as_view(),name='all-project'),
    path('summarize/<int:report_id>/',views.summarize_pdf,name='summarize_pdf'), ######## tranformer
    path('chat_with_pdf',views.index,name='index'),
    

    
    
]
######################## To Access the Media files ###################################
if settings.DEBUG:
    urlpatterns+=static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)