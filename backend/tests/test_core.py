import io
from fastapi.testclient import TestClient
from backend.app.main import app, connection, frame
from scripts.preprocess_dataset import energy_from_power
import pandas as pd

client=TestClient(app)

def test_interval_energy_and_gap():
    frame=energy_from_power(pd.DataFrame({'timestamp':[0,60,600], 'power':[1000,2000,3000]}))
    assert round(frame.iloc[0].kwh,6)==round(1/60,6)
    assert pd.isna(frame.iloc[1].kwh)

def test_api_real_data():
    assert client.get('/api/health').json()['data_ready']
    result=client.get('/api/dashboard').json()
    assert result['total_kwh']>0
    assert len(client.get('/api/buildings').json())>=7

def test_upload_validation():
    response=client.post('/api/uploads',files={'file':('test.csv',b'timestamp,power\n2020-01-01T00:00:00Z,1000\n2020-01-01T00:01:00Z,1000\n')},data={'building':'Test','unit':'W'})
    assert response.status_code==200
    assert response.json()['valid_hourly_rows']==1
    upload_id=response.json()['id']
    from pathlib import Path
    root=Path(__file__).resolve().parents[2]
    (root/'data/processed/uploads'/f'{upload_id}.parquet').unlink()
    with connection() as con:
        con.execute('DELETE FROM imports WHERE id=?',(upload_id,))
        con.execute("DELETE FROM buildings WHERE name='Test'")

def test_unix_upload_and_negative_warning():
    response=client.post('/api/uploads',files={'file':('unix.csv',b'time,watts\n1577836800,1000\n1577836860,-1\n1577836920,1000\n')},data={'building':'UnixTest','unit':'W','timestamp_column':'time','value_column':'watts'})
    assert response.status_code==200
    assert response.json()['warnings']['negative_values']==1
    upload_id=response.json()['id']
    from pathlib import Path
    root=Path(__file__).resolve().parents[2]
    (root/'data/processed/uploads'/f'{upload_id}.parquet').unlink()
    with connection() as con:
        con.execute('DELETE FROM imports WHERE id=?',(upload_id,))
        con.execute("DELETE FROM buildings WHERE name='UnixTest'")

def test_intervention_and_impact():
    response=client.post('/api/interventions',json={'building':'Academic','recommendation':'Review schedule','status':'Proposed','action':'Inspect timer'})
    assert response.status_code==200
    assert client.get('/api/interventions').status_code==200
    assert client.get('/api/impact').json()['emission_factor']['kg_per_kwh']==0.727
    assert client.patch(f"/api/interventions/{response.json()['id']}",json={'status':'In progress'}).json()['status']=='In progress'
    with connection() as con: con.execute('DELETE FROM interventions WHERE id=?',(response.json()['id'],))

def test_missing_occupancy_is_unknown():
    df=frame('Academic')
    assert df.loc[df.occupancy_count.isna(),'occupancy_status'].eq('UNKNOWN').all()
    assert df.loc[df.occupancy_provenance.ne('OBSERVED'),'occupancy_count'].isna().all()
    assert df.loc[df.occupancy_provenance.eq('OBSERVED'),'occupancy_observations'].ge(1).all()
    assert set(df.occupancy_provenance).issubset({'OBSERVED','MISSING','UNAVAILABLE','UNALIGNED'})
    hourly=client.get('/api/dashboard?building=Academic&start=2016-01-01&end=2016-01-01').json()['hourly']
    assert hourly and 'occupancy_source_file' in hourly[0]

def test_completed_intervention_estimate():
    item=client.post('/api/interventions',json={'building':'Academic','recommendation':'Review schedule','status':'Completed','action':'Test impact','effective_date':'2016-01-01'}).json()
    try:
        reports=client.get('/api/impact').json()['reports']
        report=next(x for x in reports if x['intervention_id']==item['id'])
        assert report['classification']=='estimated'
        assert report['comparable_hours']>0
        assert abs(report['co2_kg']-report['saved_kwh']*.727)<1e-6
    finally:
        with connection() as con: con.execute('DELETE FROM interventions WHERE id=?',(item['id'],))
