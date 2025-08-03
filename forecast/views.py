from rest_framework import permissions,viewsets, generics
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.db.models.functions import ExtractMonth, ExtractYear


from django.http import JsonResponse
from django.http import HttpResponse

from django.db.models import Max
from django.db.models.functions import TruncDate

from rest_framework.decorators import action
from rest_framework.views import APIView

from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render

from forecast.models import ApisUpazila,ApisUpazilaForecastDaily,ApisUpazilaForecastSteps
from forecast.serializers import dailyForecastSerializer,hourlyForecastSerializer,upazilaSerializer,upazilaForecastSerializer,upazilaSerializer,dailyForecastBanglaSerializer

import forecast.models as forecast_models
import forecast.serializers as forecast_serializers


from django_filters.rest_framework import DjangoFilterBackend

from datetime import date, datetime, timedelta
from django_pandas.io import read_frame 

import pandas as pd

import json
from django.core.serializers.json import DjangoJSONEncoder
from django.http import JsonResponse
from collections import defaultdict

# Change to Bangla Digit
def changeLangulage(e):
    
    eng = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", ".", ",", "-","T",":","Z"]
    ban = ["০", "১", "২", "৩", "৪", "৫", "৬", "৭", "৮", "৯", ".", ",", "-","T",":","Z"]

    a = str(e) + ""
    result = ""
    
    for i in range(len(a)):
        index_num = eng.index(a[i])
        result = result +  ban[index_num]
    
    return result

# Function to Return Query Forecast Date
def returnDate():

    systemStateQuery = forecast_models.ApisSystemState.objects.filter(source=1).values_list("last_update")[0]
    last_update_date = systemStateQuery[0]
    # for result in systemStateQuery[0]:
    #     print(result)
    # print('System Stae Last Update Date: ', last_update_date)
    # presentDate=datetime.today()-timedelta(days=1)
    # presentDate=datetime.today()

    presentDate = last_update_date
    
    dateInput=datetime.strftime(presentDate,'%Y-%m-%d')

    print('Forecast Day', dateInput)
    stepStart=dateInput+'T00:00:00Z'

    nextDay=presentDate+timedelta(days=1)
    nextDay=datetime.strftime(nextDay,'%Y-%m-%d')

    stepEnd=nextDay+'T00:00:00Z'

    # 2021-05-04 00:06:00.000000

    last_update_date = forecast_models.ApisSystemState.objects.values_list("last_update")

    return dateInput,stepStart,stepEnd,last_update_date[0]

#Calling Function to return Date Today
dateInput,stepStart,stepEnd,last_update_date=returnDate()

class systemStateViewSet(viewsets.ModelViewSet):
    queryset = forecast_models.ApisSystemState.objects.all()
    serializer_class = forecast_serializers.systemStateSerializer

    def list(self, request, *args, **kwargs):
        mydata = forecast_models.ApisSystemState.objects.values_list("last_update")
        return Response(mydata[0])

    # return Response(serializer.data)


class upazilaViewSet(viewsets.ModelViewSet):

    queryset=ApisUpazila.objects.all()
    serializer_class=upazilaSerializer

    def upazilaForecastByPcode(self,request,**kwargs):

        adm3_pcode=self.kwargs['adm3_pcode']
        parameter_id=self.kwargs['parameter_id']


        queryset=ApisUpazila.objects.filter(
            adm3_pcode=adm3_pcode,
            parameter_id=parameter_id
        )

        serializer=upazilaForecastSerializer(queryset,many=True)


        return Response(serializer.data)

upazila_forecast_by_pcode=upazilaViewSet.as_view({'get': 'upazilaForecastByPcode'})


class anyDayTHIforecastViewSet(APIView):
    
    def get(self, request,**kwargs):

        date=self.kwargs['date']


        queryset = forecast_models.ApisUpazilaForecastDaily.objects.filter(
            forecast_date = date,
            parameter_id=10,
            val_min__gte=72
        )

        thi_dict = defaultdict(list)
        # upazila_list=[]
        for result in queryset:
            # print(datetime.strftime(result.forecast_date,'%Y-%m-%d'), result.upazila_id)
            forecast_date = datetime.strftime(result.forecast_date,'%Y-%m-%d')
            upazila_id = result.upazila_id
            thi_dict[forecast_date].append(upazila_id)

        # print(set(thi_dict[forecast_date]))
        # value_dict = dict()
        # value = set(thi_dict[forecast_date])
        # value_dict[date]= value
        # print(value_dict)


        # df = pd.DataFrame(serializer.data)
        # grouped_df = df.groupby(['step_start'])['val_min'].size().reset_index(name='Count')
        # # print(grouped_df)
        # value_dict={}
        # for i in range(len(grouped_df)):
        #     value_dict[grouped_df.iloc[i]['step_start']]=str(grouped_df.iloc[i]['Count'])

        return JsonResponse(thi_dict,safe=False)

class dailyTHIforecastViewSet(APIView):
    
    def get(self, request,**kwargs):


        queryset = forecast_models.DailyTHIView.objects.all()
        thi_dict = defaultdict(list)
        upazila_list=[]
        for result in queryset:
            print(datetime.strftime(result.step_start,'%Y-%m-%dT%H:%M:%SZ'), result.upazila_id)
            forecast_date = datetime.strftime(result.step_start,'%Y-%m-%dT%H:%M:%SZ')
            upazila_id = result.upazila_id
            thi_dict[forecast_date].append(upazila_id)


        value_dict = {key: len(value) for key, value in thi_dict.items()}
        # print(lengths)
        # queryset=ApisUpazilaForecastDaily.objects.filter(
        # forecast_date=dateInput,
        # step_start__gte=stepStart,
        # parameter_id=10,
        # val_min__gte=72)

        # serializer = dailyForecastSerializer(queryset, many=True)
 

        # df = pd.DataFrame(serializer.data)
        # grouped_df = df.groupby(['step_start'])['val_min'].size().reset_index(name='Count')
        # # print(grouped_df)
        # value_dict={}
        # for i in range(len(grouped_df)):
        #     value_dict[grouped_df.iloc[i]['step_start']]=str(grouped_df.iloc[i]['Count'])

        return JsonResponse(value_dict,safe=False)


class MonthlyTHIforecastViewSet(APIView):
    
    def get(self, request,**kwargs):

        year = datetime.now().year
        month=self.kwargs['month_number']


        dateInput,stepStart,stepEnd,last_update_date=returnDate()
        print('Date Input in Monthly THI: ', dateInput)


        target_month = 11  # November
        target_year = 2024

        results = forecast_models.ApisUpazilaForecastDaily.objects.annotate(
            month=ExtractMonth('forecast_date'),
            year=ExtractYear('forecast_date')
        ).filter(month=target_month, year=target_year)

        # queryset = forecast_models.ApisUpazilaForecastDaily.objects.filter(
        #     forecast_date__gte = '2024-11-01',
        #     forecast_date__lte = '2024-11-10',
        #     parameter_id=10,
        #     val_min__gte=72
        # )
        
        # print(queryset)
        for result in results:
            print(result.forecast_date, result.upazila_id)
        # serializer = dailyForecastSerializer(queryset, many=True)

        # df = pd.DataFrame(serializer.data)
        # print(df)


        # daily_maximums = (
        #     ApisUpazilaForecastDaily.objects
        #     .filter(forecast_date__year=year, forecast_date__month=month,parameter_id=10)  # Filter by year and month
        #     .annotate(day=TruncDate('forecast_date'))  # Truncate to date (removing time)
        #     .values('day')  # Group by day
        #     .annotate(max_value=Max('val_min'))  # Get the maximum value for each day
        #     .order_by('day')  # Order by day
        # )

        # # Example of processing the results
        # for entry in daily_maximums:
        #     print(f"Date: {entry['day']}, Max Value: {entry['max_value']}")

        # start_date = datetime(year, month, 1)

        # if month == 12:
        #     end_date = datetime(year + 1, 1, 1) - timedelta(days=1)
        # else:
        #     end_date = datetime(year, month + 1, 1) - timedelta(days=1)


        # start_date = start_date.date()
        # end_date = end_date.date()

        # print('Start Date: ',start_date , 'End Date : ', end_date)

        # dateInput=datetime.strftime(start_date,'%Y-%m-%d')
        # stepStart=dateInput+'T00:00:00Z'

        # print('Step Start in Monthly THI: ', stepStart)

        
        # queryset=ApisUpazilaForecastDaily.objects.filter(
        # forecast_date__gte=start_date,
        # step_start__gte=stepStart,
        # parameter_id=10,
        # val_min__gte=72)

        # serializer = dailyForecastSerializer(queryset, many=True)
 

        # df = pd.DataFrame(serializer.data)
        # print(df)
        # grouped_df = df.groupby(['step_start'])['val_min'].size().reset_index(name='Count')
        # print(grouped_df)
        value_dict={}
        # for i in range(len(grouped_df)):
        #     value_dict[grouped_df.iloc[i]['step_start']]=str(grouped_df.iloc[i]['Count'])
            # print(grouped_df.iloc[i]['step_start'])
# Count
        # json_index = grouped_df.to_json(orient='index')
        # parsed_json=json.loads(json_index)
        # clean_json_data = json.dumps(parsed_json)
        # result=clean_json_data

        return JsonResponse(value_dict,safe=False)


# Return Daily Upazila Forecast
class dailyForecastViewSet(viewsets.ModelViewSet):

    last_update_date = last_update_date[0]
    print('Last Update Date in Daily Forecast: ', last_update_date)
    # last_update_date=last_update_date.strftime(last_update_date,'%Y-%m-%d')
    queryset=ApisUpazilaForecastDaily.objects.filter(
        forecast_date=last_update_date,
        step_start=stepStart,
        step_end=stepEnd,
        parameter_id=2)

    serializer_class=dailyForecastSerializer

    # df = read_frame(queryset)

    def forecastByParameter(self,request,**kwargs):

        dateInput,stepStart,stepEnd,last_update_date=returnDate()
        
        parameter_id=self.kwargs['parameter_id']
        print('Forecast By Parameter . .')
        # id = self.kwargs['id']
        # print(id)
        queryset=ApisUpazilaForecastDaily.objects.filter(
        forecast_date=dateInput,
        step_start=stepStart,
        step_end=stepEnd,
        parameter_id=parameter_id,
        source_id=1)

        serializer = dailyForecastSerializer(queryset, many=True)
        responseData=serializer.data

        if len(serializer.data)==0:

            print('No data found for this day .. ')

            parameter_id=self.kwargs['parameter_id']
            presentDate=datetime.today()-timedelta(days=1)
            dateInput=datetime.strftime(presentDate,'%Y-%m-%d')
            stepStart=dateInput+'T00:00:00Z'

            nextDay=presentDate+timedelta(days=1)
            nextDay=datetime.strftime(nextDay,'%Y-%m-%d')

            stepEnd=nextDay+'T00:00:00Z'

            
            queryset=ApisUpazilaForecastDaily.objects.filter(
                forecast_date=dateInput,
                step_start=stepStart,
                step_end=stepEnd,
                parameter_id=parameter_id
                )


            serializer = dailyForecastSerializer(queryset, many=True)
            responseData=serializer.data


        return Response(responseData)

# Forecast By Parameter and Month and Year
    def forecastByParameterAndMonthAndYear(self,request,**kwargs):

        from django.core.paginator import Paginator

        dateInput,stepStart,stepEnd,last_update_date=returnDate()
        
        parameter_id=self.kwargs['parameter_id']
        month=self.kwargs['month']
        year=self.kwargs['year']

        response_dict={'parameter':parameter_id,'month':month,'year':year}

        records = ApisUpazilaForecastDaily.objects.filter(
            forecast_date__gte = '2024-09-30',
            parameter_id=parameter_id
            ).values('forecast_date', 'val_min')

        print(records)
        # paginator = Paginator(records, 100)  # 100 records per page

        # # Display the results
        # for page_number in paginator.page_range:
        #     page = paginator.page(page_number)
        #     for record in page.object_list:
        #         print(f"Date: {record.forecast_date}, Value: {record.val_min}")

        # databaseDate= datetime.strptime(date,'%Y-%m-%d')

        # stepStart=date+'T00:00:00Z'
        # # print('Step Start: ', stepStart)

        # nextDay=databaseDate+timedelta(days=1)
        # nextDay=datetime.strftime(nextDay,'%Y-%m-%d')

        # stepEnd=nextDay+'T00:00:00Z'

        
        # queryset=ApisUpazilaForecastDaily.objects.filter(
        #     forecast_date=last_update_date[0],
        #     step_start__gte = stepStart,
        #     step_end__lte=stepEnd,
        #     parameter_id=parameter_id
        #     )

        # if(queryset).exists():
        #     response_dict={ "status": "success","message": "Data has been fetched!"}
        # else:
        #     response_dict={"result":None}
        #     return Response(response_dict)
            

        # serializer = dailyForecastSerializer(queryset, many=True)
        # responseData=serializer.data

        # df=pd.DataFrame(responseData)
        # new_df= df[df['val_min'] > 72].groupby(['adm2_pcode','district']).size().reset_index(name='count')
        # result=[]

        # for index, row in new_df.iterrows():
        #     value_dict={}
        #     value_dict['district_id']=row['adm2_pcode']
        #     value_dict['district_name']=row['district']
        #     value_dict['alert']=row['count']

        #     result.append(value_dict)
        
        # response_dict["result"]=result
        
        return Response(response_dict)


# Forecast by Parameter and Date
    def forecastByParameterAndDate(self,request,**kwargs):


        dateInput,stepStart,stepEnd,last_update_date=returnDate()
        
        parameter_id=self.kwargs['parameter_id']
        date=self.kwargs['date']

        databaseDate= datetime.strptime(date,'%Y-%m-%d')

        stepStart=date+'T00:00:00Z'
        # print('Step Start: ', stepStart)

        nextDay=databaseDate+timedelta(days=1)
        nextDay=datetime.strftime(nextDay,'%Y-%m-%d')

        stepEnd=nextDay+'T00:00:00Z'

        
        queryset=ApisUpazilaForecastDaily.objects.filter(
            forecast_date=last_update_date[0],
            step_start__gte = stepStart,
            step_end__lte=stepEnd,
            parameter_id=parameter_id
            )

        if(queryset).exists():
            response_dict={ "status": "success","message": "Data has been fetched!"}
        else:
            response_dict={"result":None}
            return Response(response_dict)
            

        serializer = dailyForecastSerializer(queryset, many=True)
        responseData=serializer.data

        df=pd.DataFrame(responseData)
        new_df= df[df['val_min'] > 72].groupby(['adm2_pcode','district']).size().reset_index(name='count')
        result=[]

        for index, row in new_df.iterrows():
            value_dict={}
            value_dict['district_id']=row['adm2_pcode']
            value_dict['district_name']=row['district']
            value_dict['alert']=row['count']

            result.append(value_dict)
        
        response_dict["result"]=result
        
        return Response(response_dict)


# Forecast by Parameter and Date and District
    def forecastByParameterAndDateAndDistrict(self,request,**kwargs):

        dateInput,stepStart,stepEnd,last_update_date=returnDate()
        
        # parameter_id=self.kwargs['parameter_id']
        date=self.kwargs['date']
        district = self.kwargs['district']

        databaseDate= datetime.strptime(date,'%Y-%m-%d')

        stepStart=date+'T00:00:00Z'
        # print('Step Start: ', stepStart)

        nextDay=databaseDate+timedelta(days=1)
        nextDay=datetime.strftime(nextDay,'%Y-%m-%d')

        stepEnd=nextDay+'T00:00:00Z'

        # print('Step End: ', stepEnd)

        parameter_id_list=[1,2,3,9,10,12,13]

        parameter_dict={ 
            1:'rf', 2:'temp', 3:'rh', 4:'tempdew',5:'smois',6:'windspeed',7:'winddir',8:'cldcvr',
            9:'windgust',10:'thi',11:'tempbc',12:'thi_broilers',13:'thi_layers'
            }
        

        queryset=ApisUpazilaForecastDaily.objects.filter(
            forecast_date=last_update_date[0],
            step_start__gte = stepStart,
            step_end__lte=stepEnd
            )

        if(queryset).exists():
            response_dict={ "status": "success","message": "Data has been fetched!"}
        else:
            response_dict={"result":None}
            return Response(response_dict)

        serializer = dailyForecastSerializer(queryset, many=True)
        responseData=serializer.data
        df=pd.DataFrame(responseData)

        districtedGroupedDF= df[df['adm2_pcode']==int(district)].groupby(
            ['adm2_pcode','district','name','step_start','parameter_id']
            ).agg(max_max_amount=('val_max', 'max'),max_min_amount=('val_max', 'min'),min_min_amount=('val_min', 'min'),min_max_amount=('val_min', 'max')).reset_index()


        upazila_list=list(districtedGroupedDF['name'].unique())
        # print(upazila_list)

        result_dict={
            "district_id": next(iter(set(districtedGroupedDF.adm2_pcode.to_list()))),
            "district_name": next(iter(set(districtedGroupedDF.district.to_list()))),
            "from_date": next(iter(set(districtedGroupedDF.step_start.to_list()))),
            'weather':[]
        }



        for upazila in upazila_list:

            tempDF=districtedGroupedDF[districtedGroupedDF['name']==upazila]

            weateher_dict={
                "name":next(iter(set(tempDF.name.to_list()))),
                "forecast_date":next(iter(set(tempDF.step_start.to_list())))
            }

            for index, row in tempDF.iterrows():

                parameter_id = int(row['parameter_id'])
                parameter_name=parameter_dict[parameter_id]

                if(parameter_id==2):

                    weateher_dict[f'{parameter_name}'+'_max_max']=row['max_max_amount']
                    weateher_dict[f'{parameter_name}'+'_max_min']=row['max_min_amount']
                    weateher_dict[f'{parameter_name}'+'_min_max']=row['min_max_amount']
                    weateher_dict[f'{parameter_name}'+'_min_min']=row['min_min_amount']

                elif (parameter_name !=2):

                    weateher_dict[f'{parameter_name}'+'_max']=row['max_max_amount']
                    weateher_dict[f'{parameter_name}'+'_min']=row['min_min_amount']

            result_dict['weather'].append(weateher_dict)


        # json_result={"result":result_dict}
        response_dict["result"]=result_dict
        return Response(response_dict)

# Forecast by Parameter and Date and District
    def forecastByParameterAndDateAndDistrictBangla(self,request,**kwargs):

        dateInput,stepStart,stepEnd,last_update_date=returnDate()
        
        # parameter_id=self.kwargs['parameter_id']
        date=self.kwargs['date']
        district = self.kwargs['district']

        databaseDate= datetime.strptime(date,'%Y-%m-%d')

        stepStart=date+'T00:00:00Z'
        # print('Step Start: ', stepStart)

        nextDay=databaseDate+timedelta(days=1)
        nextDay=datetime.strftime(nextDay,'%Y-%m-%d')

        stepEnd=nextDay+'T00:00:00Z'

        # print('Step End: ', stepEnd)

        parameter_id_list=[1,2,3,9,10,12,13]

        parameter_dict={ 
            1:'rf', 2:'temp', 3:'rh', 4:'tempdew',5:'smois',6:'windspeed',7:'winddir',8:'cldcvr',
            9:'windgust',10:'thi',11:'tempbc',12:'thi_broilers',13:'thi_layers'
            }
        

        queryset=ApisUpazilaForecastDaily.objects.filter(
            forecast_date=last_update_date[0],
            step_start__gte = stepStart,
            step_end__lte=stepEnd
            )

        if(queryset).exists():
            response_dict={ "status": "success","message": "Data has been fetched!"}
        else:
            response_dict={"result":None}
            return Response(response_dict)

        serializer = dailyForecastBanglaSerializer(queryset, many=True)
        responseData=serializer.data
        df=pd.DataFrame(responseData)
        # print(df)

        districtedGroupedDF= df[df['adm2_pcode']==int(district)].groupby(
            ['adm2_pcode','district','district_bn','name','name_bn','step_start','parameter_id']
            ).agg(max_max_amount=('val_max', 'max'),max_min_amount=('val_max', 'min'),min_min_amount=('val_min', 'min'),min_max_amount=('val_min', 'max')).reset_index()


        upazila_list=list(districtedGroupedDF['name'].unique())
        # print(upazila_list)

        result_dict={
            "district_id": next(iter(set(districtedGroupedDF.adm2_pcode.to_list()))),
            "district_name": next(iter(set(districtedGroupedDF.district.to_list()))),
            "district_name_bn": next(iter(set(districtedGroupedDF.district_bn.to_list()))),
            "from_date": changeLangulage(next(iter(set(districtedGroupedDF.step_start.to_list())))),
            'weather':[]
        }



        for upazila in upazila_list:

            tempDF=districtedGroupedDF[districtedGroupedDF['name']==upazila]

            weateher_dict={
                "name":next(iter(set(tempDF.name.to_list()))),
                "name_bn":next(iter(set(tempDF.name_bn.to_list()))),
                "forecast_date":changeLangulage(next(iter(set(tempDF.step_start.to_list()))))
            }

            for index, row in tempDF.iterrows():

                parameter_id = int(row['parameter_id'])
                parameter_name=parameter_dict[parameter_id]

                if(parameter_id==2):

                    weateher_dict[f'{parameter_name}'+'_max_max']=changeLangulage(row['max_max_amount'])
                    weateher_dict[f'{parameter_name}'+'_max_min']=changeLangulage(row['max_min_amount'])
                    weateher_dict[f'{parameter_name}'+'_min_max']=changeLangulage(row['min_max_amount'])
                    weateher_dict[f'{parameter_name}'+'_min_min']=row['min_min_amount']

                elif (parameter_name !=2):

                    weateher_dict[f'{parameter_name}'+'_max']=row['max_max_amount']
                    weateher_dict[f'{parameter_name}'+'_min']=row['min_min_amount']

            result_dict['weather'].append(weateher_dict)


        # json_result={"result":result_dict}
        response_dict["result"]=result_dict
        return Response(response_dict)


    def requiredValues(self,parameter_id):
        
        queryset=ApisUpazilaForecastDaily.objects.filter(
        forecast_date=dateInput,
        step_start=stepStart,
        step_end=stepEnd,
        parameter_id=parameter_id)

        serializer = dailyForecastSerializer(queryset, many=True)
 
    
        df = pd.DataFrame(serializer.data)
        print(df)

        maximum=max(df['val_max'])
        minimum=max(df['val_min'])


        return round(maximum,2),round(minimum,2)
    
    def dailyMaxMin(self,request):


        parameter_id=1
        maxRf,minRf=self.requiredValues(parameter_id)

        parameter_id=2
        maxTemp,minTemp=self.requiredValues(parameter_id)

        parameter_id=3
        maxHu,minHu=self.requiredValues(parameter_id)

        parameter_id=6
        maxWind,minWind=self.requiredValues(parameter_id)

        parameter_id=10
        maxTHI,minTHI=self.requiredValues(parameter_id)

        daily_max_min_data={
            'forecast_date':dateInput,
            'Rainfall':{'maximum':maxRf,'minimum':minRf},
            'Temperature':{'maximum':maxTemp,'minimum':minTemp},
            'Relative Humidity':{'maximum':maxHu,'minimum':minHu},
            'Wind Speed':{'maximum':maxWind,'minimum':minWind},
            'THI':{'maximum':maxTHI,'minimum':minTHI},
        }
        # data=df.to_json()

        

        return Response(daily_max_min_data)

    
    # print(serializer.data)

    def forecastByParameterAndDateRange(self,request,**kwargs):

        dateInput,stepStart,stepEnd,last_update_date=returnDate()
        parameter_id=self.kwargs['parameter_id']
        start_date=datetime.strptime(self.kwargs['start_date'],"%Y-%m-%d")
        end_date= datetime.strptime(self.kwargs['end_date'],"%Y-%m-%d") 



        resultDict = defaultdict(dict)

        max_amounts_per_date = (
            ApisUpazilaForecastDaily.objects
            .filter(
                parameter_id=10,
                forecast_date__range=[start_date, end_date]
                )
            .values('forecast_date')  # Group by transaction_date
            .annotate(val_min__max=Max('val_min'))  # Annotate with the maximum amount
            .order_by('forecast_date')  # Optional: order by date
            )


        for entry in max_amounts_per_date:
            resultDict[entry['forecast_date'].strftime("%Y-%m-%d")]=entry['val_min__max']



        return JsonResponse(resultDict)

daily_max_min=dailyForecastViewSet.as_view({'get': 'dailyMaxMin'})
forecast_by_paremeter=dailyForecastViewSet.as_view({'get':'forecastByParameter'})
forecast_by_paremeter_and_date=dailyForecastViewSet.as_view({'get':'forecastByParameterAndDate'})
forecast_by_paremeter_and_month_and_year=dailyForecastViewSet.as_view({'get':'forecastByParameterAndMonthAndYear'})
# 
forecast_by_paremeter_and_date_district=dailyForecastViewSet.as_view({'get':'forecastByParameterAndDateAndDistrict'})
forecast_by_paremeter_and_date_district_bangla=dailyForecastViewSet.as_view({'get':'forecastByParameterAndDateAndDistrictBangla'})

# 

forecast_by_paremeter_and_daterange=dailyForecastViewSet.as_view({'get':'forecastByParameterAndDateRange'})


class hourlyForecastViewSet(viewsets.ModelViewSet):
    
    queryset=ApisUpazilaForecastSteps.objects.filter(
        upazila_id=1,
        forecast_date=dateInput,
        parameter_id=2
        )

    serializer_class=hourlyForecastSerializer



    # Forecast Step by Parameter
    def forecastStepByParameter(self,request,**kwargs):

        parameter_id=self.kwargs['parameter_id']
        presentDate=datetime.today()

        dateInput=datetime.strftime(presentDate,'%Y-%m-%d')
        stepStart=dateInput+'T00:00:00Z'

        nextDay=presentDate+timedelta(days=1)
        nextDay=datetime.strftime(nextDay,'%Y-%m-%d')

        stepEnd=nextDay+'T00:21:00Z'

        
        queryset=ApisUpazilaForecastSteps.objects.filter(
            forecast_date=dateInput,
            step_end__lte = stepEnd,
            parameter_id=parameter_id
            )


        serializer = hourlyForecastSerializer(queryset, many=True)
        responseData=serializer.data

        if len(serializer.data)==0:

            parameter_id=self.kwargs['parameter_id']

            presentDate=datetime.today()-timedelta(days=1)
            dateInput=datetime.strftime(presentDate,'%Y-%m-%d')
            stepStart=dateInput+'T00:00:00Z'

            nextDay=presentDate+timedelta(days=1)
            nextDay=datetime.strftime(nextDay,'%Y-%m-%d')

            stepEnd=nextDay+'T00:21:00Z'

            
            queryset=ApisUpazilaForecastSteps.objects.filter(
                forecast_date=dateInput,
                step_end__lte = stepEnd,
                parameter_id=parameter_id
                )


            serializer = hourlyForecastSerializer(queryset, many=True)
            responseData=serializer.data

        return Response(responseData)

    # Forecast Step by Upazila ID and Parameter
    def forecastStepByUpazilaParameter(self,request,**kwargs):

        upazila_id=self.kwargs['upazila_id']
        parameter_id=self.kwargs['parameter_id']

        print('Last Update Date in Forecast Step By Upazila Parameter : ', last_update_date[0])
        presentDate=last_update_date[0]
        # presentDate=datetime.today()

        dateInput=datetime.strftime(presentDate,'%Y-%m-%d')
        stepStart=dateInput+'T00:00:00Z'

        nextDay=presentDate+timedelta(days=1)
        nextDay=datetime.strftime(nextDay,'%Y-%m-%d')

        stepEnd=nextDay+'T00:21:00Z'

        
        queryset=ApisUpazilaForecastSteps.objects.filter(

            upazila_id=upazila_id,
            forecast_date=dateInput,
            step_end__lte = stepEnd,
            parameter_id=parameter_id
            )


        serializer = hourlyForecastSerializer(queryset, many=True)
        responseData=serializer.data

        if len(serializer.data)==0:

            upazila_id=self.kwargs['upazila_id']
            parameter_id=self.kwargs['parameter_id']

            presentDate=datetime.today()-timedelta(days=1)
            dateInput=datetime.strftime(presentDate,'%Y-%m-%d')
            stepStart=dateInput+'T00:00:00Z'

            nextDay=presentDate+timedelta(days=1)
            nextDay=datetime.strftime(nextDay,'%Y-%m-%d')

            stepEnd=nextDay+'T00:21:00Z'

            
            queryset=ApisUpazilaForecastSteps.objects.filter(
                upazila_id=upazila_id,
                forecast_date=dateInput,
                step_end__lte = stepEnd,
                parameter_id=parameter_id
                )


            serializer = hourlyForecastSerializer(queryset, many=True)
            responseData=serializer.data

        return Response(responseData)



forecast_step_by_paremeter=hourlyForecastViewSet.as_view({'get':'forecastStepByParameter'})
forecast_step_by_upazila_paremeter=hourlyForecastViewSet.as_view({'get':'forecastStepByUpazilaParameter'})


@api_view(['GET'])
def forecastHome(request):

    context={
    "upazila": "http://127.0.0.1:8000/forecast/upazila/",
    "daily-forecast": "http://127.0.0.1:8000/forecast/daily-forecast/",
    "hourly-forecast": "http://127.0.0.1:8000/forecast/hourly-forecast/"
        }
        
    return Response(context)