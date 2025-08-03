from rest_framework import serializers
from rest_framework.serializers import Serializer,FileField

from forecast.models import ApisUpazilaForecastDaily,ApisUpazilaForecastSteps,ApisUpazila

import forecast.models as forecast_models
from pagination import LargeResultsSetPagination,StandardResultsSetPagination


class systemStateSerializer(serializers.ModelSerializer):

    class Meta:
        model = forecast_models.ApisSystemState
        fields = '__all__' 


class upazilaSerializer(serializers.ModelSerializer):

    upazila_id=serializers.SerializerMethodField()


    def get_upazila_id(self,ApisUpazila):
        upazila_id=ApisUpazilaForecastSteps.objects.filter(upazila_id=ApisUpazila.id).values_list('upazila_id', flat=True)[0]
        return upazila_id


    class Meta:

        model=ApisUpazila
        fields=['id','adm3_pcode','name','adm2_pcode','district','upazila_id']

        pagination_class = LargeResultsSetPagination


class upazilaForecastSerializer(serializers.ModelSerializer):

    # 'step_start','step_end','val_min','val_avg','val_max'

    upazila_id=serializers.SerializerMethodField()
    forecast_date=serializers.SerializerMethodField()
    step_start=serializers.SerializerMethodField()

    def get_upazila_id(self,ApisUpazila):
        upazila_id=ApisUpazilaForecastSteps.objects.filter(upazila_id=ApisUpazila.id).values_list('upazila_id', flat=True)[0]
        return upazila_id

    
    def get_forecast_date(self,ApisUpazila):
        forecast_date=ApisUpazilaForecastSteps.objects.filter(upazila_id=ApisUpazila.id).values_list('forecast_date', flat=True)[0]
        return forecast_date

        
    def get_step_start(self,ApisUpazila):
        step_start=ApisUpazilaForecastSteps.objects.filter(upazila_id=ApisUpazila.id).values_list('step_start', flat=True)[0:2]
        return step_start


    class Meta:

        model=ApisUpazila
        fields=['adm3_pcode','id','name','upazila_id','forecast_date','step_start']

        pagination_class = LargeResultsSetPagination

    
class dailyForecastBanglaSerializer(serializers.ModelSerializer):

    # upazila=upazilaSerializer()
    adm3_pcode=serializers.SerializerMethodField()
    adm2_pcode=serializers.SerializerMethodField()
    district = serializers.SerializerMethodField()
    name=serializers.SerializerMethodField()
    name_bn=serializers.SerializerMethodField()
    district_bn=serializers.SerializerMethodField()


    def get_adm3_pcode(self,ApisUpazilaForecastDaily):
        adm3_pcode = ApisUpazila.objects.filter(id=ApisUpazilaForecastDaily.upazila_id).values_list('adm3_pcode', flat=True)[0]
        return adm3_pcode

    def get_adm2_pcode(self,ApisUpazilaForecastDaily):
        adm2_pcode = ApisUpazila.objects.filter(id=ApisUpazilaForecastDaily.upazila_id).values_list('adm2_pcode', flat=True)[0]
        return adm2_pcode
    
    def get_district(self,ApisUpazilaForecastDaily):
        district = ApisUpazila.objects.filter(id=ApisUpazilaForecastDaily.upazila_id).values_list('district', flat=True)[0]
        return district

    def get_name(self,ApisUpazilaForecastDaily):
        name = ApisUpazila.objects.filter(id=ApisUpazilaForecastDaily.upazila_id).values_list('name', flat=True)[0]
        return name

    def get_name_bn(self,ApisUpazilaForecastDaily):
        get_name_bn = ApisUpazila.objects.filter(id=ApisUpazilaForecastDaily.upazila_id).values_list('name_bn', flat=True)[0]
        return get_name_bn

    def get_district_bn(self,ApisUpazilaForecastDaily):
        get_district_bn = ApisUpazila.objects.filter(id=ApisUpazilaForecastDaily.upazila_id).values_list('district_bn', flat=True)[0]
        return get_district_bn


    class Meta:

        model= ApisUpazilaForecastDaily
        fields=[
            'parameter_id','upazila_id','adm3_pcode','adm2_pcode','district','district_bn','name','name_bn',
            'forecast_date','step_start','step_end','val_min','val_avg','val_max']

        pagination_class = LargeResultsSetPagination


class dailyForecastSerializer(serializers.ModelSerializer):

    # upazila=upazilaSerializer()
    adm3_pcode=serializers.SerializerMethodField()
    adm2_pcode=serializers.SerializerMethodField()
    district = serializers.SerializerMethodField()
    name=serializers.SerializerMethodField()


    def get_adm3_pcode(self,ApisUpazilaForecastDaily):
        adm3_pcode = ApisUpazila.objects.filter(id=ApisUpazilaForecastDaily.upazila_id).values_list('adm3_pcode', flat=True)[0]
        return adm3_pcode

    def get_adm2_pcode(self,ApisUpazilaForecastDaily):
        adm2_pcode = ApisUpazila.objects.filter(id=ApisUpazilaForecastDaily.upazila_id).values_list('adm2_pcode', flat=True)[0]
        return adm2_pcode
    
    def get_district(self,ApisUpazilaForecastDaily):
        district = ApisUpazila.objects.filter(id=ApisUpazilaForecastDaily.upazila_id).values_list('district', flat=True)[0]
        return district

    def get_name(self,ApisUpazilaForecastDaily):
        name = ApisUpazila.objects.filter(id=ApisUpazilaForecastDaily.upazila_id).values_list('name', flat=True)[0]
        return name

    class Meta:

        model= ApisUpazilaForecastDaily
        fields=['parameter_id','upazila_id','adm3_pcode','adm2_pcode','district','name','forecast_date','step_start','step_end','val_min','val_avg','val_max']

        pagination_class = LargeResultsSetPagination

class hourlyForecastSerializer(serializers.ModelSerializer):

    adm3_pcode=serializers.SerializerMethodField()
    name=serializers.SerializerMethodField()

    def get_adm3_pcode(self,ApisUpazilaForecastSteps):
        adm3_pcode = ApisUpazila.objects.filter(id=ApisUpazilaForecastSteps.upazila_id).values_list('adm3_pcode', flat=True)[0]
        return adm3_pcode
    
    def get_name(self,ApisUpazilaForecastSteps):
        name = ApisUpazila.objects.filter(id=ApisUpazilaForecastSteps.upazila_id).values_list('name', flat=True)[0]
        return name

    class Meta:
        
        model=ApisUpazilaForecastSteps
        fields=['upazila_id','parameter_id','adm3_pcode','name','forecast_date','step_start','step_end','val_min','val_avg','val_max']

        pagination_class = LargeResultsSetPagination



