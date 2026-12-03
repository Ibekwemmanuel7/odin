ODIN

The All-Seeing Eye of the Built Environment

Project Overview

ODIN is a geospatial property intelligence platform that combines satellite imagery, GIS analytics, computer vision, machine learning, and risk modeling to assess property-level flood exposure and environmental risk.



The initial case study focuses on Hurricane Beryl and its impact on properties across the Houston-Galveston region.

Research Question

Can satellite imagery and deep learning be used to identify flood-affected properties following Hurricane Beryl and estimate property-level risk?



Objectives

Objective 1

Acquire and process pre- and post-Hurricane Beryl satellite imagery.



Objective 2

Build a flood extent mapping workflow.



Objective 3

Train a U-Net model for flood segmentation.



Objective 4

Overlay flood predictions with building footprints.



Objective 5

Determine property-level flood exposure.



Objective 6

Generate explainable property risk scores.



Study Area

Houston-Galveston Region, Texas, USA



Event: Hurricane Beryl



Data Sources

Satellite Imagery

Sentinel-2

Landsat 8/9

Building Footprints

Microsoft Building Footprints

OpenStreetMap

Elevation Data

Copernicus DEM

USGS DEM

Weather and Flood Data

NOAA

FEMA

Hurricane Beryl datasets

Machine Learning

Primary Model

U-Net



Task

Semantic Segmentation



Input

Satellite Imagery



Output

Flood Mask



Classes:



Flooded

Non-Flooded

Property Intelligence Pipeline

Satellite Imagery



↓



Flood Segmentation (U-Net)



↓



Flood Extent



↓



Building Footprints



↓



Property Exposure Analysis



↓



Property Risk Score



Technology Stack

Geospatial

GeoPandas

Rasterio

Shapely

Machine Learning

PyTorch

TorchVision

Data Engineering

Pandas

NumPy

MLOps

MLflow

Docker

Cloud

AWS

Dashboard

Streamlit

Deliverables

Flood segmentation model

Flood extent maps

Property exposure database

Property risk assessment engine

Interactive dashboard

End-to-end geospatial AI pipeline

Long-Term Vision

ODIN evolves into a property intelligence platform capable of assessing climate and disaster risk from satellite imagery using state-of-the-art computer vision and geospatial analytics.

