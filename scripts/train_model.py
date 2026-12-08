import json
from pathlib import Path
import joblib
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BASE = ['hour_of_day', 'weekday', 'weekend', 'working_day', 'lag_1', 'lag_24']

def features(frame):
    frame = frame.sort_values(['building', 'hour']).copy()
    frame['hour_of_day'] = frame.hour.dt.hour
    frame['weekday'] = frame.hour.dt.day_of_week
    frame['weekend'] = (frame.weekday >= 5).astype(int)
    frame['lag_1'] = frame.groupby('building').kwh.shift(1)
    frame['lag_24'] = frame.groupby('building').kwh.shift(24)
    frame['occupancy_known'] = frame.occupancy_count.notna().astype(int)
    return frame

def train():
    data = features(pd.read_parquet(ROOT / 'data/processed/hourly.parquet'))
    data = data[data.kwh.notna() & data.lag_1.notna() & data.lag_24.notna()].copy()
    cutoff1, cutoff2 = data.hour.quantile([.7, .85])
    train = data[data.hour <= cutoff1]; test = data[data.hour > cutoff2]
    common_test = test[test.occupancy_known.eq(1)]
    results = {}
    target = ROOT / 'models/trained'; target.mkdir(parents=True, exist_ok=True)
    for name, cols, subset in [('consumption', BASE, data), ('occupancy', BASE + ['occupancy_count', 'occupancy_known'], data[data.occupancy_known.eq(1)])]:
        tr = subset[subset.hour <= cutoff1]; te = subset[subset.hour > cutoff2]
        if len(tr) < 100 or len(te) < 20:
            results[name] = {'status': 'insufficient known occupancy test coverage'}; continue
        model = HistGradientBoostingRegressor(max_iter=100, max_leaf_nodes=25, random_state=42)
        model.fit(tr[cols].fillna(-1), tr.kwh)
        predicted = model.predict(te[cols].fillna(-1))
        common_pred = model.predict(common_test[cols].fillna(-1))
        results[name] = {'train_rows': len(tr), 'test_rows': len(te), 'mae_kwh': float(mean_absolute_error(te.kwh, predicted)), 'rmse_kwh': float(np.sqrt(mean_squared_error(te.kwh, predicted))), 'wape': float(np.abs(te.kwh-predicted).sum()/te.kwh.abs().sum()), 'common_occupancy_test_rows':len(common_test), 'common_test_mae_kwh':float(mean_absolute_error(common_test.kwh,common_pred))}
        joblib.dump({'model': model, 'columns': cols, 'cutoffs': [str(cutoff1), str(cutoff2)]}, target / f'{name}.joblib')
    metrics = ROOT / 'models/evaluation/metrics.json'; metrics.parent.mkdir(parents=True, exist_ok=True)
    metrics.write_text(json.dumps(results, indent=2))
    db=ROOT/'backend/coolops.db'
    if db.exists():
        import sqlite3
        with sqlite3.connect(db) as con:
            con.execute('DELETE FROM model_evaluations')
            con.executemany('INSERT INTO model_evaluations(model,metrics) VALUES(?,?)',[(name,json.dumps(values)) for name,values in results.items()])
    print(json.dumps(results, indent=2))
    return results

if __name__ == '__main__': train()
