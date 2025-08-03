import numpy as np
import pandas as pd
import geopandas as gpd

import libpysal as ps
import matplotlib.pyplot as plt
import matplotlib as mpl

from mgwr.gwr import GWR, MGWR
from mgwr.sel_bw import Sel_BW
from mgwr.utils import compare_surfaces, truncate_colormap

from spglm.family import Poisson, Binomial

from sklearn.metrics import mean_squared_error as mse
from libpysal.weights import Queen, Rook, KNN
from pysal.lib import weights
import esda


import splot
from splot.esda import moran_scatterplot,lisa_cluster,plot_local_autocorrelation
from esda.moran import Moran
from splot.esda import plot_moran
from splot.esda import moran_scatterplot
from esda.moran import Moran_Local
from splot.esda import lisa_cluster
from splot.esda import plot_local_autocorrelation


import plotly.express as px
import plotly.graph_objects as go
import plotly
import plotly.figure_factory as ff
from plotly.subplots import make_subplots

import os.path
PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))



def returnDataset():
    
    fmdGeoRiskMap=gpd.read_file(f"{PROJECT_ROOT}/fmdRiskGeoData.json")
    # fmdGeoRiskMap=gpd.read_file('/Volumes/dssDevelopment/djangular/APIs/observed/scripts/fmdRiskGeoData.json')
    fmdGeoRiskData=gpd.GeoDataFrame(fmdGeoRiskMap)

    def getX(pt):return (pt.x)
    def getY(pt):return (pt.y)

    fmdGeoRiskData = fmdGeoRiskData.to_crs(epsg=3857)
    centroidseries=fmdGeoRiskData['geometry'].centroid

    X_Map = map(getX, centroidseries)
    X=[t for t in X_Map]

    Y_Map = map(getY, centroidseries)
    Y=[t for t in Y_Map]

    fmdGeoRiskData['centroid']=fmdGeoRiskData.centroid

    fmdGeoRiskData['X']=X
    fmdGeoRiskData['Y']=Y
    fmdGeoRiskData.head()
    columnList=fmdGeoRiskData.columns.to_list()
    gdf=fmdGeoRiskData.copy(deep=True)
    
    gdf=gdf.to_crs(crs=4326)
    
    return gdf,columnList



def computeMoran(gdf,columnList,weight):
    
    if weight == "QUEEN":
         w=Queen.from_dataframe(gdf)
    elif weight == "ROOK":
         w=Rook.from_dataframe(gdf)
    elif weight == "KNN":
        w=KNN.from_dataframe(gdf,k=8)
    

    y=gdf['Log_Overall_Incidence']
    gdf['lag']=weights.lag_spatial(w,y)

    mi=esda.Moran(gdf['lag'],w)
    lisa=esda.Moran_Local(gdf['lag'],w)

    # print(lisa.p_sim)

    sig = lisa.p_sim < 0.05
    hotspot = sig * lisa.q==1
    coldspot = sig * lisa.q==3
    doughnut = sig * lisa.q==2
    diamond = sig * lisa.q==4

    spots = ['n.sig.', 'hot spot']
    labels = [spots[i] for i in hotspot*1]

    gdf=gdf.assign(cl=labels)

    filter = gdf["cl"]=="hot spot"
    hotspotCities=list(gdf.where(filter).District.dropna().values)

    # print(hotspotCities)
    # print(gdf['cl'])

    colors=gdf['cl'].map({'hot spot':'red', 'n.sig.':'green'})
    # print(colors)

    df = pd.DataFrame(gdf[['id','District','cl']+columnList[2:20]])
    # print(df)
    return df, colors,mi,lisa




# print(columnList)
# print(gdf.crs)


def returnHotspot(df, colors):

    from urllib.request import urlopen
    import json
    import plotly.express as px


    f = open(f"{PROJECT_ROOT}/fmdRiskGeoData.json")
    bangladeshJson = json.load(f)


    # df=gpd.read_file('/Volumes/dssDevelopment/djangular/APIs/observed/scripts/new.json')
    # df=df[['id','District','Log_Overall_Incidence']]
    # df=pd.read_json('/Volumes/dssDevelopment/djangular/APIs/observed/scripts/incidenceData.json')

    
    hoverList=df.columns.to_list()
    # print(hoverList)

    fig = px.choropleth_mapbox(df,geojson=bangladeshJson,
        locations='id', color='cl',hover_data=['District','cl'],
        mapbox_style="carto-positron",zoom=6, 
        center = {"lat":  23.80000,"lon":90.504932},opacity=0.5,
        labels={'Incedence Rate':'Log_Overall_Incidence'}
        )

    # fig.update_layout(margin={"r":0,"t":0,"l":0,"b":0})
    fig.update_layout(
    autosize=False,
    width=600,
    height=700,
    margin={"r":0,"t":0,"l":0,"b":0},
    coloraxis_showscale=False,
    showlegend=False
    # showscale = False
    )

    fig.update_coloraxes(showscale=False)
    fig.update_geos(fitbounds="locations")

    jsonFig=plotly.io.to_json(fig, validate=True, pretty=False, remove_uids=True, engine=None)


    print(fig.layout)

    return jsonFig


gdf,columnList=returnDataset()
df, colors,mi,lisa=computeMoran(gdf,columnList,"QUEEN")
# jsonFig=returnHotspot(df, colors)
# print(jsonFig)

def whichLag(lagParameter):
    weight=lagParameter.split('_')
    return weight[0]
    # print(weight[0])

def moranScatterPlot(lagParameter):

    weight=lagParameter.split('_')
    print(weight[0])

    gdf,columnList=returnDataset()
    df, colors,mi,lisa=computeMoran(gdf,columnList,weight[0])

    moranValueHeading=["Moran's I", 
    'P Values (Random Distribution)','Z Test (Random Distribution)', 
    'P Values (Normal Distribution)','Z Test (Normal Distribution)']
    moranValueList=[mi.I,mi.p_rand,mi.z_rand,mi.p_norm,mi.z_norm]
    print(moranValueList)
    moranValueDict=list(zip(moranValueHeading,moranValueList))
    moranDF=pd.DataFrame(moranValueDict, columns=['Statistical Parameter','Value'])
    print(moranDF)





    # x=gdf['Log_Overall_Incidence']
    # y=gdf['lag']

    fig1 = px.scatter(gdf, x="Log_Overall_Incidence", y="lag", trendline="ols")
#   Making Subplots
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        specs=[[{"type": "table"}],
            [{"type": "scatter"}]
            ]
    )

# Adding Dataframe as Table

    fig.add_trace(
        go.Table(
            header=dict(
                values=moranDF.columns,
                font=dict(size=10),
                align="left"
            ),
            cells=dict(
                values=[moranDF[k].tolist() for k in moranDF.columns],
                align = "left")
        ),
        row=1, col=1
    )

    # MORAN's I Line plot
 

    fig.add_trace(

    go.Scatter(
        x=gdf['Log_Overall_Incidence'],
        y=gdf['lag'],
        mode="markers"
    ),
    row=2, col=1
)




    fig.update_layout(
        autosize=False,
        width=600,
        height=400,
        margin={"r":5,"t":0,"l":40,"b":0},
        coloraxis_showscale=False,
        #showlegend=False
        # showscale = False
        )


    fig.update_coloraxes(showscale=False)

    jsonFig=plotly.io.to_json(fig, validate=True, pretty=False, remove_uids=True, engine=None)

    return jsonFig

# gdf,columnList=returnDataset()
# df, colors=computeMoran(gdf,columnList)
# jsonFig=moranScatterPlot(gdf)