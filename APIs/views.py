from django.shortcuts import render
from django.http import HttpResponse

from rest_framework.response import Response
from rest_framework.decorators import api_view

from django.core.files.storage import FileSystemStorage
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.conf import settings
import re
from django.conf import settings
import os


@api_view(['GET'])
def home(request):

    context={
        'forecast':'http://114.31.28.234:8501/forecast/',
        'observed':'http://114.31.28.234:8501/observed/',
        # 'observedClimatology':'http://127.0.0.1:8000/observedClimatology/',
        # 'climatology':'http://127.0.0.1:8000/climatology/',
        # 'transport':'http://127.0.0.1:8000/transport/'

        # '1':'http://127.0.0.1:8000/figureByParameter/1'
        
        }
        
    return Response(context)


@api_view(['GET'])
def upload(request):

    context={'Upload':'Successfull'}

    return Response(context)

@csrf_exempt
def upload_file(request):
    if request.method == 'POST' and request.FILES['file']:
        file = request.FILES['file']
        fs = FileSystemStorage()
        filename = fs.save(file.name, file)
        file_url = fs.url(filename)
        return JsonResponse({'file_url': file_url})
    return JsonResponse({'error': 'File not uploaded'}, status=400)


# Helper function to parse filename details
def parse_filename(filename):
    # Regex to extract components
    # It accounts for the optional random suffix before .pdf (e.g., _aHtnuIm)
    match = re.match(r'(.+?)_Livestock_Advisory_Bulletin_(.+?)_(\d{4}-\d{2}-\d{2})_(.+?)(?:_[a-zA-Z0-9]{7})?\.pdf', filename)
    if match:
        bulletin_type = match.group(1).replace('_', ' ') # e.g., 'Coldwave', 'Heatwave', 'Flood'
        area = match.group(2).replace('_', ' ').strip()
        date = match.group(3)
        lang = match.group(4)

        # Handle the "null" bug for area names
        if area.lower() == 'null':
            area = None # Or 'Unknown Area', or handle as per your frontend needs

        return {
            'file_name': filename,
            'file_path': os.path.join(settings.MEDIA_URL, filename), # Full URL path
            'type': bulletin_type,
            'area': area,
            'date': date,
            'lang': lang
        }
    return None # Return None if filename does not match expected format


@api_view(['GET'])
def get_uploaded_files(request):
    # Get query parameters
    query_type = request.query_params.get('type') # e.g., 'Heatwave', 'Coldwave'
    query_area = request.query_params.get('area') # e.g., 'Barguna', 'Dhaka'
    query_date = request.query_params.get('date') # e.g., '2025-01-15'
    query_lang = request.query_params.get('lang') # e.g., 'English', 'Bangla'

    file_list = []
    media_path = settings.MEDIA_ROOT

    if not os.path.exists(media_path):
        return Response({'files': []}, status=200)

    for filename in os.listdir(media_path):
        if filename.endswith('.pdf') and filename != 'Districts1.json': # Exclude non-pdf files and specific known files
            file_details = parse_filename(filename)
            if file_details:
                # Apply filters
                match = True
                if query_type and file_details['type'].lower() != query_type.lower():
                    match = False
                if query_area and file_details['area'] and file_details['area'].lower() != query_area.lower():
                    match = False
                # If query_date is provided, filter by date
                if query_date and file_details['date'] != query_date:
                    match = False
                if query_lang and file_details['lang'].lower() != query_lang.lower():
                    match = False

                if match:
                    file_list.append(file_details)

    # Sort the files, e.g., by date descending
    file_list.sort(key=lambda x: x['date'], reverse=True)

    return Response({'files': file_list}, status=200)
