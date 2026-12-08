"""Held-out building generalization check; never used for alert thresholds."""
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from train_model import ROOT, features, BASE

def evaluate():
    data=features(pd.read_parquet(ROOT/'data/processed/hourly.parquet'))
    data=data[data.kwh.notna() & data.lag_1.notna() & data.lag_24.notna()]
    cutoff=pd.Timestamp(joblib.load(ROOT/'models/trained/consumption.joblib')['cutoffs'][1])
    results={}
    common_test=data[data.building.eq('Academic') & data.hour.gt(cutoff) & data.occupancy_known.eq(1)]
    for name, columns in [('consumption',BASE),('occupancy',BASE+['occupancy_count','occupancy_known'])]:
        subset=data if name=='consumption' else data[data.occupancy_known.eq(1)]
        train=subset[subset.building.ne('Academic') & subset.hour.le(cutoff)]
        test=common_test
        model=HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=25,random_state=42)
        model.fit(train[columns].fillna(-1),train.kwh)
        predicted=model.predict(test[columns].fillna(-1))
        results[name]={'held_out_building':'Academic','train_rows':len(train),'test_rows':len(test),'mae_kwh':float(mean_absolute_error(test.kwh,predicted)),'rmse_kwh':float(np.sqrt(mean_squared_error(test.kwh,predicted))),'wape':float(np.abs(test.kwh-predicted).sum()/test.kwh.abs().sum())}
    target=ROOT/'models/evaluation/heldout_building.json';target.write_text(json.dumps(results,indent=2))
    print(json.dumps(results,indent=2))

if __name__=='__main__':evaluate()
