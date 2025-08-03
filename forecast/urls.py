from django.urls import path,include
from rest_framework import routers


from forecast import views
from forecast.views import daily_max_min,forecast_by_paremeter,forecast_step_by_paremeter,forecast_step_by_upazila_paremeter,upazila_forecast_by_pcode

router = routers.DefaultRouter()

# router.register(r'daily-forecast-by-parameter/(?P<id>\d+)',views.dailyForecastViewSet,basename='dailyForecast')

router.register(r'system-state',views.systemStateViewSet,basename='update-date')
router.register(r'upazila',views.upazilaViewSet,basename='upazila')
router.register(r'daily-forecast',views.dailyForecastViewSet,basename='dailyForecast')
# router.register(r'daily-forecast-date-range',views.dailyForecastDaterangeViewSet.as_view(),basename='dailyForecastDateRange')
router.register(r'hourly-forecast',views.hourlyForecastViewSet,basename='hourlyForecast')

urlpatterns = [

    # path('',views.forecastHome),
    path('', include((router.urls,'forecast'))),
    path('daily-thi-forecast/',views.dailyTHIforecastViewSet.as_view(),name='dailyTHIForecast'),
    path('any-day-thi-forecast/<slug:date>',views.anyDayTHIforecastViewSet.as_view(),name='anyDayTHIForecast'),
    path('monthly-thi-forecast/<slug:month_number>/',views.MonthlyTHIforecastViewSet.as_view(),name='monthlyTHIForecast'),
    # router.register(r'daily-forecast-date-range',views.dailyForecastDaterangeViewSet.as_view(),basename='dailyForecastDateRange')
    path('daily-max-min',daily_max_min),
    path('forecast-by-parameter/<slug:parameter_id>/',forecast_by_paremeter),
    path('forecast-by-parameter-and-date/<slug:parameter_id>/<slug:date>/',views.forecast_by_paremeter_and_date),

    path('forecast-by-parameter-and-month-and-year/<slug:parameter_id>/<slug:month>/<slug:year>/',views.forecast_by_paremeter_and_month_and_year),

    path('forecast-by-date-and-district/<slug:date>/<slug:district>',views.forecast_by_paremeter_and_date_district),
    path('forecast-by-date-and-district-bangla/<slug:date>/<slug:district>',views.forecast_by_paremeter_and_date_district_bangla),
    # 

    path('forecast-by-parameter-and-daterange/<slug:parameter_id>/<slug:start_date>/<slug:end_date>/',views.forecast_by_paremeter_and_daterange),
    path('forecast-step-by-parameter/<slug:parameter_id>/',forecast_step_by_paremeter),
    path('forecast-step-by-upazila-parameter/<slug:upazila_id>/<slug:parameter_id>/',forecast_step_by_upazila_paremeter),

    path('upazila-forecast-by-pcode/<slug:adm3_pcode>/<slug:parameter_id>/',upazila_forecast_by_pcode),
]