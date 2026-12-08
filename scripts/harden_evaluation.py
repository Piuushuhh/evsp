"""Paired calendar-block bootstrap; observational errors only."""
import json
import joblib
import numpy as np
import pandas as pd
from train_model import ROOT, features

data=features(pd.read_parquet(ROOT/'data/processed/hourly.parquet'))
data=data[data.kwh.notna() & data.lag_1.notna() & data.lag_24.notna() & data.occupancy_known.eq(1)].copy()
bundles={n:joblib.load(ROOT/f'models/trained/{n}.joblib') for n in ('consumption','occupancy')}
cutoffs=[pd.Timestamp(x) for x in bundles['consumption']['cutoffs']]
result={'kind':'observational prediction error, not waste labels','difference':'occupancy MAE minus consumption MAE','seed':42,'replicates':2000,'periods':{}}
for period,mask in [('validation',data.hour.gt(cutoffs[0]) & data.hour.le(cutoffs[1])),('test',data.hour.gt(cutoffs[1]))]:
 d=data[mask].copy()
 for name,b in bundles.items():d[name]=np.abs(d.kwh-b['model'].predict(d[b['columns']].fillna(-1)))
 d['difference']=d.occupancy-d.consumption
 output={'rows':len(d),'start':str(d.hour.min()),'end':str(d.hour.max()),'per_building':d.groupby('building')[['consumption','occupancy','difference']].mean().to_dict('index'),'bootstrap':{}}
 for days in (1,7,14):
  block=((d.hour-d.hour.min()).dt.total_seconds()//(days*86400)).astype(int)
  grouped=d.groupby(block).difference.agg(['sum','count']).to_numpy()
  rng=np.random.default_rng(42);indices=rng.integers(0,len(grouped),(2000,len(grouped)))
  sampled=grouped[indices];values=sampled[:,:,0].sum(axis=1)/sampled[:,:,1].sum(axis=1)
  output['bootstrap'][str(days)]={'blocks':len(grouped),'difference_kwh':float(d.difference.mean()),'ci95_percentile_kwh':np.quantile(values,[.025,.975]).tolist()}
 result['periods'][period]=output
train=data[data.hour.le(cutoffs[0])]
result['low_occupancy_sensitivity']={}
for q in (.05,.1,.2):
 thresholds=train.groupby('building').occupancy_count.quantile(q)
 test=data[data.hour.gt(cutoffs[1])].copy();test['threshold']=test.building.map(thresholds)
 result['low_occupancy_sensitivity'][str(q)]={'training_thresholds':thresholds.to_dict(),'test_rows_below_threshold':int(test.occupancy_count.le(test.threshold).sum()),'test_denominator':len(test),'recommendations_enabled':False}
target=ROOT/'research/results/hardening.json';target.write_text(json.dumps(result,indent=2));print(target)
