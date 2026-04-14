import math
import warnings
import numpy as np
import pandas as pd
from scipy.fftpack import fft
from datetime import timedelta
from sklearn.cluster import DBSCAN
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from scipy.stats import entropy
warnings.filterwarnings("ignore")
pd.options.mode.chained_assignment = None

# Read in CSV (hardcode it) and process datetime columns, then filter out nonvalid values in insulin data
# ITS CASE SENSITIVE
def read_csv():
    CGMData = pd.read_csv('CGMData.csv', low_memory=(False))
    insulinData = pd.read_csv('InsulinData.csv', low_memory=(False))
    CGMData['datetime']=pd.to_datetime(CGMData['Date'] + ' ' + CGMData['Time'])
    insulinData['datetime']=pd.to_datetime(insulinData['Date'] + ' ' + insulinData['Time'])
    cleanInsData = insulinData.loc[insulinData['BWZ Carb Input (grams)'].notna() & insulinData['BWZ Carb Input (grams)']>0]
    cleanInsData = cleanInsData.sort_values(by='datetime')
    cleanInsData = cleanInsData.reset_index().drop(columns = 'index')
    CGM = CGMData.sort_values(by='datetime')
    CGM = CGMData.reset_index().drop(columns = 'index')
    return (cleanInsData, CGM)

# can change to math.floor unlesss it gives issues, curently allows for max value to be in bin of its own
def binData(insulinData):
    binMin = insulinData['BWZ Carb Input (grams)'].min()
    binMax = insulinData['BWZ Carb Input (grams)'].max()
    numBin = math.floor((binMax-binMin)/20)
    insulinData['bin'] = insulinData['BWZ Carb Input (grams)'].apply(lambda x: chooseBin(x, binMax, binMin))
    return insulinData, numBin

# assigning bin, can remove if not an issue
def chooseBin(x, binMax, binMin):
    bin = math.floor((x-binMin)/20)
    if x == binMax:
        bin -= 1
    return bin

# create meal features from project 2, adding additional features is seriously messing with kmeans
def createmealfeaturematrix(mealData):
    cleanMealData = mealData.replace(np.nan,0).dropna()
    mealFeat = pd.DataFrame()
    firstPowMax = []
    firstIndexMax = []
    secondPowMax = []
    secondIndexMax = []
    thirdPowMax = []
    for i in range(len(cleanMealData)):
        fftdata = abs(fft(cleanMealData.iloc[i].values.tolist())).tolist()
        sorted = abs(fft(cleanMealData.iloc[i].values.tolist())).tolist()
        sorted.sort()
        firstPowMax.append(sorted[-2])
        secondPowMax.append(sorted[-3])
        thirdPowMax.append(sorted[-4])
        firstIndexMax.append(fftdata.index(sorted[-2]))
        secondIndexMax.append(fftdata.index(sorted[-3]))
    mealFeat['secondPowMax'] = secondPowMax
    mealFeat['thirdPowMax'] = thirdPowMax
    return mealFeat

# how are bins being sorted?? same as project 2 but saving bin data
def createmealdata(tm, CGM):
    valid = []
    bins = []
    for idx in range(0,len(tm['datetime'])-1):
        start = tm['datetime'][idx]
        end = tm['datetime'][idx+1]
        diff = abs(end - start)
        if diff > pd.to_timedelta(2, unit = 'h'):
            start = pd.to_datetime(start - timedelta(minutes = 30))
            end = pd.to_datetime(start + timedelta(minutes = 150))
            data = CGM.loc[(CGM['datetime'] > start) & (CGM['datetime'] <= end)]['Sensor Glucose (mg/dL)']
            if data.notnull().values.all() and len(data) >= 30:
                valid.append(data.tolist())
                bins.append(tm['bin'][idx])
    valid = pd.DataFrame(valid)
    return valid, bins

# example from dbscan tutorial (DONT USE UNLESS YOU UNDERSTAND WHAT ITS DOING)
# change to be iterative and stop when number of clusters equals actual bin number or bisect
def dbscan(featMat):
    X = featMat
    X = StandardScaler().fit_transform(X)
    db = DBSCAN(eps = 0.4, min_samples = 3).fit(X)
    core_samples_mask = np.zeros_like(db.labels_, dtype = bool)
    core_samples_mask[db.core_sample_indices_] = True
    labels = db.labels_
    return labels

# printing results to csv
def printRes(array):
    results = pd.DataFrame(array).T
    print(results)
    results.to_csv('Result.csv',header=False,index=False)

# take bin with most data points and split with kmeans
def kmeansSplit(dbscanlabels, numBin, mealfeatures):
    if max(dbscanlabels) + 1 < numBin:
        while max(dbscanlabels) < numBin-1:
            max_bin = getBinMax(dbscanlabels)
            cluster = []
            for item in range(len(dbscanlabels)):
                if dbscanlabels[item] == max_bin:
                    cluster.append(item)
            data = mealfeatures.iloc[cluster]
            bisected = KMeans(n_clusters = 2).fit(data)
            newLab = bisected.labels_
            newLab[newLab == 0] = max_bin
            newLab[newLab ==1] = max(dbscanlabels) + 1
            idx = 0
            for num in cluster:
                dbscanlabels[num] = newLab[idx]
                idx+=1
    return dbscanlabels

# Get bin with most number of dta points
def getBinMax(labels):
    maxbin = 0
    most = 0
    for i in range(max(labels)):
        big = np.count_nonzero(labels == i)
        if big>most:
            most = big
            maxbin = i
    return maxbin

# sums up errors for each label type, dbscan has no centroid, average of each cluster
def getSSE(labels, data):
    SSE = 0
    for i in range(max(labels) + 1):
        a = data[labels == i] - np.mean(data[labels == i])
        SSE += np.sum(a ** 2)
    return SSE

# make the ground truth table
def createTruthTab(origin, labels, numBin):
    truthTab = np.zeros((numBin, numBin))
    origin = np.array(origin)
    labels = np.array(labels)
    for i in range(numBin):
        a = origin[labels == i]
        for j in range(len(a)):
            truthTab[i][int(a[j])] += 1
    return truthTab

# calculate entropy of ground truth table
def getEntropy(truthTab, numBin):
    tot = truthTab.sum()
    totEntropy = 0
    for i in range(numBin):
        ent = 0
        clustSum = truthTab[i].sum()
        if clustSum == 0:
            continue
        for j in range(numBin):
            if truthTab[i, j] == 0:
                continue
            p = truthTab[i, j] / clustSum
            e = -p * np.log(p)
            ent += e
        totEntropy += (clustSum / tot) * ent
    return totEntropy

# calcualte purity using truthTab
def getPurity(truthTab, numBin):
    tot = truthTab.sum()
    totalPur = 0
    for i in range(numBin):
        maxVal = truthTab[i].max()
        cluster = truthTab[i].sum()
        if cluster == 0:
            continue
        purity = maxVal / cluster
        totalPur += (cluster / tot) * purity
    return totalPur

# 1. read in data
insulinData, CGMData = read_csv()
insulinData, numBin = binData(insulinData)

# 2. create meal feature matrix
mealMat, binArr = createmealdata(insulinData, CGMData)
featMat = createmealfeaturematrix(mealMat)

# 3. run clustering
kMeans = KMeans(n_clusters = numBin).fit(featMat)
K_SSE = kMeans.inertia_
labels = dbscan(featMat)
dbData = kmeansSplit(np.array(labels), numBin, featMat)
dbSSE = getSSE(np.array(dbData), np.array(binArr))

# 4. calculate validation values
K_TruthTab = createTruthTab(binArr, labels, numBin)
dbTruthTab = createTruthTab(binArr, dbData, numBin)
K_Entropy = getEntropy(K_TruthTab, numBin)
dbEntropy = getEntropy(dbTruthTab, numBin)
K_Pur = getPurity(K_TruthTab, numBin)
dbPur = getPurity(dbTruthTab, numBin)

printRes([K_SSE,dbSSE,K_Entropy,dbEntropy,K_Pur,dbPur])
