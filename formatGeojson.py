import json
# f = open('/Volumes/dssDevelopment/djangular/APIs/counties.json')
f = open('/Volumes/dssDevelopment/djangular/APIs/fmdGeoRiskData.geojson')
  
# returns JSON object as 
# a dictionary
data = json.load(f)
del data['crs']

featureList=data['features']

print(data['features'][0].keys())

i = 0
for i in range(len(featureList)):
    featureList[i]['id']=f'{i+1}'

#  print({'id':f'{i+1}'})

print(data['features'][0].keys())

fileNew='fmdRiskGeoJSON.json'
with open(fileNew, 'w+') as f:
    json.dump(data, f, indent=2)