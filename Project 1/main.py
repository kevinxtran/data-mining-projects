import pandas as pd
import numpy as np

cgm=pd.read_csv('C:\\Users\\kdott\\Desktop\\ASU MCS\\Spring 2023\\CSE 572 Data Mining\\Project 1\\CGMData.csv',low_memory=False,usecols=['Date','Time','Sensor Glucose (mg/dL)'])
ins=pd.read_csv('C:\\Users\\kdott\\Desktop\\ASU MCS\\Spring 2023\\CSE 572 Data Mining\\Project 1\\InsulinData.csv',low_memory=False)

#cgm=pd.read_csv('CGMData.csv',low_memory=False,usecols=['Date','Time','Sensor Glucose (mg/dL)'])
#ins=pd.read_csv('InsulinData.csv',low_memory=False)

cgm['date_time_stamp']=pd.to_datetime(cgm['Date'] + ' ' + cgm['Time'])
temp=cgm[cgm['Sensor Glucose (mg/dL)'].isna()]['Date'].unique()

cgm=cgm.set_index('Date').drop(index=temp).reset_index()
test=cgm.copy()
test=test.set_index(pd.DatetimeIndex(cgm['date_time_stamp']))

ins['date_time_stamp']=pd.to_datetime(ins['Date'] + ' ' + ins['Time'])

#list1
startAuto=ins.sort_values(by='date_time_stamp',ascending=True).loc[ins['Alarm']=='AUTO MODE ACTIVE PLGM OFF'].iloc[0]['date_time_stamp']
auto_df=cgm.sort_values(by='date_time_stamp',ascending=True).loc[cgm['date_time_stamp']>=startAuto]

manual=cgm.sort_values(by='date_time_stamp',ascending=True).loc[cgm['date_time_stamp']<startAuto]
auto_index=auto_df.copy()
auto_index=auto_index.set_index('date_time_stamp')

list1=auto_index.groupby('Date')['Sensor Glucose (mg/dL)'].count().where(lambda x:x>0.8*288).dropna().index.tolist()
auto_index=auto_index.loc[auto_index['Date'].isin(list1)]

#(In order of the whole day, just daytime, and overnight)
#(% in Hyperglycemia (> 180 mg/dL))
hypePerWholeAuto=(auto_index.between_time('0:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[auto_index['Sensor Glucose (mg/dL)']>180].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
hypePerDayAuto=(auto_index.between_time('6:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[auto_index['Sensor Glucose (mg/dL)']>180].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
hypePerNightAuto=(auto_index.between_time('0:00:00','05:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[auto_index['Sensor Glucose (mg/dL)']>180].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)

#(% in Hyperglycemia critical (> 250 mg/dL))
hypePerCritWholeAuto=(auto_index.between_time('0:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[auto_index['Sensor Glucose (mg/dL)']>250].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
hypePerCritDayAuto=(auto_index.between_time('6:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[auto_index['Sensor Glucose (mg/dL)']>250].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
hypePerCritNightAuto=(auto_index.between_time('0:00:00','05:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[auto_index['Sensor Glucose (mg/dL)']>250].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)

#(% in range (CGM >= 70 mg/dL and CGM <= 180 mg/dL))
ranWholeAuto=(auto_index.between_time('0:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[(auto_index['Sensor Glucose (mg/dL)']>=70) & (auto_index['Sensor Glucose (mg/dL)']<=180)].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
ranDayAuto=(auto_index.between_time('6:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[(auto_index['Sensor Glucose (mg/dL)']>=70) & (auto_index['Sensor Glucose (mg/dL)']<=180)].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
ranNightAuto=(auto_index.between_time('0:00:00','05:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[(auto_index['Sensor Glucose (mg/dL)']>=70) & (auto_index['Sensor Glucose (mg/dL)']<=180)].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)

#(% in range secondary (CGM >= 70 mg/dL and CGM <= 150 mg/dL))
ranSecWholeAuto=(auto_index.between_time('0:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[(auto_index['Sensor Glucose (mg/dL)']>=70) & (auto_index['Sensor Glucose (mg/dL)']<=150)].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
ranSecDayAuto=(auto_index.between_time('6:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[(auto_index['Sensor Glucose (mg/dL)']>=70) & (auto_index['Sensor Glucose (mg/dL)']<=150)].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
ranSecNightAuto=(auto_index.between_time('0:00:00','05:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[(auto_index['Sensor Glucose (mg/dL)']>=70) & (auto_index['Sensor Glucose (mg/dL)']<=150)].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)

#(% in hypoglycemia level 1 (CGM < 70 mg/dL))
hypoLvl1WholeAuto=(auto_index.between_time('0:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[auto_index['Sensor Glucose (mg/dL)']<70].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
hypoLvl1DayAuto=(auto_index.between_time('6:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[auto_index['Sensor Glucose (mg/dL)']<70].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
hypoLvl1NightAuto=(auto_index.between_time('0:00:00','05:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[auto_index['Sensor Glucose (mg/dL)']<70].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)

#(% in hypoglycemia level 2 (CGM < 54 mg/dL))
hypoLvl2WholeAuto=(auto_index.between_time('0:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[auto_index['Sensor Glucose (mg/dL)']<54].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
hypoLvl2DayAuto=(auto_index.between_time('6:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[auto_index['Sensor Glucose (mg/dL)']<54].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
hypoLvl2NightAuto=(auto_index.between_time('0:00:00','05:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[auto_index['Sensor Glucose (mg/dL)']<54].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)

manIndex=manual.copy()
manIndex=manIndex.set_index('date_time_stamp')


#list2
list2=manIndex.groupby('Date')['Sensor Glucose (mg/dL)'].count().where(lambda x:x>0.8*288).dropna().index.tolist()
manIndex=manIndex.loc[manIndex['Date'].isin(list2)]

#(% in Hyperglycemia (> 180 mg/dL))
hypePerWholeMan=(manIndex.between_time('0:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[manIndex['Sensor Glucose (mg/dL)']>180].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
hypePerDayMan=(manIndex.between_time('6:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[manIndex['Sensor Glucose (mg/dL)']>180].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
hypePerNightMan=(manIndex.between_time('0:00:00','05:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[manIndex['Sensor Glucose (mg/dL)']>180].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)

#(% in Hyperglycemia critical (> 250 mg/dL))
hypePerCritWholeMan=(manIndex.between_time('0:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[manIndex['Sensor Glucose (mg/dL)']>250].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
hypePerCritDayMan=(manIndex.between_time('6:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[manIndex['Sensor Glucose (mg/dL)']>250].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
hypePerCritNightMan=(manIndex.between_time('0:00:00','05:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[manIndex['Sensor Glucose (mg/dL)']>250].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)

#(%  in range (CGM >= 70 mg/dL and CGM <= 180 mg/dL))
ranWholeMan=(manIndex.between_time('0:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[(manIndex['Sensor Glucose (mg/dL)']>=70) & (manIndex['Sensor Glucose (mg/dL)']<=180)].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
ranDayMan=(manIndex.between_time('6:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[(manIndex['Sensor Glucose (mg/dL)']>=70) & (manIndex['Sensor Glucose (mg/dL)']<=180)].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
ranNightMan=(manIndex.between_time('0:00:00','05:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[(manIndex['Sensor Glucose (mg/dL)']>=70) & (manIndex['Sensor Glucose (mg/dL)']<=180)].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)

#(%  in range secondary (CGM >= 70 mg/dL and CGM <= 150 mg/dL))
ranSecWholeMan=(manIndex.between_time('0:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[(manIndex['Sensor Glucose (mg/dL)']>=70) & (manIndex['Sensor Glucose (mg/dL)']<=150)].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
ranSecDayMan=(manIndex.between_time('6:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[(manIndex['Sensor Glucose (mg/dL)']>=70) & (manIndex['Sensor Glucose (mg/dL)']<=150)].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
ranSecNightMan=(manIndex.between_time('0:00:00','05:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[(manIndex['Sensor Glucose (mg/dL)']>=70) & (manIndex['Sensor Glucose (mg/dL)']<=150)].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)

#(% in hypoglycemia level 1 (CGM < 70 mg/dL))
hypoLvl1WholeMan=(manIndex.between_time('0:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[manIndex['Sensor Glucose (mg/dL)']<70].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
hypoLvl1DayMan=(manIndex.between_time('6:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[manIndex['Sensor Glucose (mg/dL)']<70].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
hypoLvl1NightMan=(manIndex.between_time('0:00:00','05:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[manIndex['Sensor Glucose (mg/dL)']<70].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)

#(% in hypoglycemia level 2 (CGM < 54 mg/dL))
hypoLvl2WholeMan=(manIndex.between_time('0:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[manIndex['Sensor Glucose (mg/dL)']<54].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
hypoLvl2DayMan=(manIndex.between_time('6:00:00','23:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[manIndex['Sensor Glucose (mg/dL)']<54].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)
hypoLvl2NightMan=(manIndex.between_time('0:00:00','05:59:59')[['Date','Time','Sensor Glucose (mg/dL)']].loc[manIndex['Sensor Glucose (mg/dL)']<54].groupby('Date')['Sensor Glucose (mg/dL)'].count()/288*100)

result_df = pd.DataFrame({'hypePer_overnight':[hypePerNightMan.mean(axis=0),hypePerNightAuto.mean(axis=0)],
'hypePer_critical_overnight':[ hypePerCritNightMan.mean(axis=0),hypePerCritNightAuto.mean(axis=0)],
'percent_range_overnight':[ ranNightMan.mean(axis=0),ranNightAuto.mean(axis=0)],
'percent_range_secondary_overnight':[ ranSecNightMan.mean(axis=0),ranSecNightAuto.mean(axis=0)],
'percent_hypo_lvl1_overnight':[ hypoLvl1NightMan.mean(axis=0),hypoLvl1NightAuto.mean(axis=0)],
'percent_hypo_lvl2_overnight':[ np.nan_to_num(hypoLvl2NightMan.mean(axis=0)),hypoLvl2NightAuto.mean(axis=0)],
                           'hypePer_day':[ hypePerDayMan.mean(axis=0),hypePerDayAuto.mean(axis=0)],
                           'hypePer_critical_day':[ hypePerCritDayMan.mean(axis=0),hypePerCritDayAuto.mean(axis=0)],
                           'percent_range_day':[ ranDayMan.mean(axis=0),ranDayAuto.mean(axis=0)],
                           'percent__range_sec_day':[ ranSecDayMan.mean(axis=0),ranSecDayAuto.mean(axis=0)],
                           'percent_hypo_lvl1_day':[ hypoLvl1DayMan.mean(axis=0),hypoLvl1DayAuto.mean(axis=0)],
                           'percent_hypo_lvl2_day':[ hypoLvl2DayMan.mean(axis=0),hypoLvl2DayAuto.mean(axis=0)],

                           'hypePer_whole':[ hypePerWholeMan.mean(axis=0),hypePerWholeAuto.mean(axis=0)],
                           'hypePer_critical_whole':[ hypePerCritWholeMan.mean(axis=0),hypePerCritWholeAuto.mean(axis=0)],
                           'percent_range_whole':[ ranWholeMan.mean(axis=0),ranWholeAuto.mean(axis=0)],
                           'percent_range_sec_whole':[ ranSecWholeMan.mean(axis=0),ranSecWholeAuto.mean(axis=0)],
                           'percent_hypo_lvl1_whole':[ hypoLvl1WholeMan.mean(axis=0),hypoLvl1WholeAuto.mean(axis=0)],
                           'percent_hypo_lvl2_whole':[ hypoLvl2WholeMan.mean(axis=0),hypoLvl2WholeAuto.mean(axis=0)]                
},
                          index=['manual_mode','auto_mode'])

result_df.to_csv('C:\\Users\kdott\\Desktop\\ASU MCS\\Spring 2023\\CSE 572 Data Mining\\Project 1\\Result.csv',header=False,index=False)
#result_df.to_csv('Result.csv',header=False,index=False)




