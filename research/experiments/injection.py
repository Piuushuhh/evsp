"""Controlled synthetic evaluation. Never modifies source or processed data."""
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
from train_model import features

def run():
    data=features(pd.read_parquet(ROOT/'data/processed/hourly.parquet'))
    data=data[data.kwh.notna() & data.lag_1.notna() & data.lag_24.notna() & data.occupancy_known.eq(1)].copy()
    cutoff=pd.Timestamp(joblib.load(ROOT/'models/trained/consumption.joblib')['cutoffs'][1])
    test=data[data.hour.gt(cutoff)].copy()
    rng=np.random.default_rng(42)
    labels=rng.random(len(test))<0.05
    actual=test.kwh.to_numpy().copy()
    actual[labels]+=np.maximum(actual[labels]*0.5,5)
    results={'experiment':'synthetic positive energy injection on common held-out observed-occupancy rows','rows':len(test),'injected_rows':int(labels.sum()),'seed':42,'models':{}}
    for name in ('consumption','occupancy'):
        bundle=joblib.load(ROOT/f'models/trained/{name}.joblib')
        predicted=bundle['model'].predict(test[bundle['columns']].fillna(-1))
        # Fixed energy excess threshold; calibrated labels remain synthetic.
        flagged=(actual-predicted)>5
        tn,fp,fn,tp=confusion_matrix(labels,flagged,labels=[False,True]).ravel()
        results['models'][name]={'precision':float(precision_score(labels,flagged,zero_division=0)),'recall':float(recall_score(labels,flagged,zero_division=0)),'f1':float(f1_score(labels,flagged,zero_division=0)),'false_positive_rate':float(fp/(fp+tn)),'tp':int(tp),'fp':int(fp),'fn':int(fn),'tn':int(tn)}
    target=ROOT/'research/results/injection.json';target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(results,indent=2))
    print(json.dumps(results,indent=2))

if __name__=='__main__':run()
