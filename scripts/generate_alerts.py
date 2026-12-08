import sqlite3
from pathlib import Path
import joblib
import pandas as pd
from train_model import ROOT, features, BASE

def generate():
    data=features(pd.read_parquet(ROOT/'data/processed/hourly.parquet'))
    data=data[data.kwh.notna() & data.lag_1.notna() & data.lag_24.notna()].copy()
    alerts=[]
    for model_name in ('consumption','occupancy'):
        model_path=ROOT/f'models/trained/{model_name}.joblib'
        if not model_path.exists(): continue
        trained=joblib.load(model_path)
        subset=data if model_name=='consumption' else data[data.occupancy_known.eq(1)].copy()
        subset['expected']=trained['model'].predict(subset[trained['columns']].fillna(-1))
        residual=subset.kwh-subset.expected
        threshold=max(float(residual[residual>0].quantile(.99)),1)
        subset=subset[residual.gt(threshold)].copy()
        subset['excess']=(subset.kwh-subset.expected).clip(lower=0)
        subset['score']=subset.excess/threshold
        subset['severity']=subset.score.map(lambda x:'High' if x>=2 else 'Moderate')
        subset['recommendation']=subset.apply(lambda r:'Investigate HVAC schedules and standby loads' if r.occupancy_status=='UNOCCUPIED' else ('Review overnight operating schedules' if r.hour.hour<6 else ('Review weekend operating schedules' if r.hour.day_of_week>=5 else 'Review unusual consumption pattern')),axis=1)
        alerts.extend((r.building,str(r.hour),float(r.kwh),float(r.expected),float(r.excess),r.occupancy_status,r.severity,float(r.score),f'Actual exceeded {model_name} expected by {r.excess:.2f} kWh; occupancy {r.occupancy_status}. Investigate, cause unconfirmed.',r.recommendation,model_name) for r in subset.itertuples())
    db=ROOT/'backend/coolops.db'
    with sqlite3.connect(db) as con:
        con.execute('DELETE FROM anomalies')
        con.executemany('''INSERT INTO anomalies(building,hour,actual_kwh,expected_kwh,excess_kwh,occupancy_status,severity,score,evidence,recommendation,model) VALUES(?,?,?,?,?,?,?,?,?,?,?)''',alerts)
    print(f'{len(alerts)} investigation alerts across available models')

if __name__=='__main__':generate()
