import io
import json
import sqlite3
from pathlib import Path
from datetime import datetime

import pandas as pd
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data/processed/hourly.parquet'
DB = ROOT / 'backend/coolops.db'
app = FastAPI(title='CoolOps API')
app.add_middleware(CORSMiddleware, allow_origins=['http://localhost:5173'], allow_methods=['*'], allow_headers=['*'])

def connection():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init():
    with connection() as con:
        con.executescript('''
        CREATE TABLE IF NOT EXISTS imports(id INTEGER PRIMARY KEY, filename TEXT, rows INTEGER, warnings TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS buildings(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, source TEXT);
        CREATE TABLE IF NOT EXISTS interventions(id INTEGER PRIMARY KEY, building TEXT NOT NULL, recommendation TEXT NOT NULL, status TEXT NOT NULL, action TEXT NOT NULL, effective_date TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS anomalies(id INTEGER PRIMARY KEY, building TEXT, hour TEXT, actual_kwh REAL, expected_kwh REAL, excess_kwh REAL, occupancy_status TEXT, severity TEXT, score REAL, evidence TEXT, recommendation TEXT, model TEXT);
        CREATE INDEX IF NOT EXISTS idx_anomalies_building_hour ON anomalies(building,hour);
        CREATE TABLE IF NOT EXISTS emission_factors(id INTEGER PRIMARY KEY, kg_per_kwh REAL, source TEXT, version TEXT, fiscal_year TEXT);
        CREATE TABLE IF NOT EXISTS model_evaluations(id INTEGER PRIMARY KEY, model TEXT, metrics TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS analysis_jobs(id INTEGER PRIMARY KEY, name TEXT, status TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        INSERT OR IGNORE INTO emission_factors VALUES(1,0.727,'CEA CO2 Baseline Database v21.0, Appendix C Table B, weighted average including RES and cross-border transfers; tCO2/MWh = kgCO2/kWh', '21.0 (November 2025)', '2023-24');
        INSERT OR IGNORE INTO buildings(name,source) VALUES('Academic','I-BLEND'),('Boys_main','I-BLEND'),('Girls_main','I-BLEND'),('Facilities','I-BLEND'),('Lecture','I-BLEND'),('Library','I-BLEND'),('Mess','I-BLEND');
        ''')
init()

def frame(building=None, start=None, end=None):
    if not DATA.exists(): raise HTTPException(503, 'Processed dataset unavailable; run scripts/preprocess_dataset.py')
    df = pd.read_parquet(DATA)
    upload_dir=ROOT/'data/processed/uploads'
    if upload_dir.exists():
        files=list(upload_dir.glob('*.parquet'))
        if files: df=pd.concat([df]+[pd.read_parquet(p) for p in files],ignore_index=True)
    if building: df = df[df.building.eq(building)]
    if start: df = df[df.hour.ge(pd.Timestamp(start))]
    if end: df = df[df.hour.lt(pd.Timestamp(end)+pd.Timedelta(days=1))]
    return df

def serial(df):
    return json.loads(df.to_json(orient='records', date_format='iso'))

@app.get('/api/health')
def health(): return {'status': 'ok', 'data_ready': DATA.exists()}

@app.get('/api/buildings')
def buildings():
    df = frame()
    return serial(df.groupby('building', as_index=False).agg(total_kwh=('kwh','sum'), first=('hour','min'), last=('hour','max')))

@app.get('/api/dashboard')
def dashboard(building: str | None = None, start: str | None = None, end: str | None = None):
    df = frame(building,start,end)
    valid = df.dropna(subset=['kwh'])
    daily = valid.groupby('date', as_index=False).kwh.sum()
    occupied = valid.groupby('occupancy_status').kwh.sum().to_dict()
    provenance = valid.groupby('occupancy_provenance', dropna=False).size().to_dict()
    return {'total_kwh': float(valid.kwh.sum()), 'average_daily_kwh': float(daily.kwh.mean()) if len(daily) else 0, 'occupied_breakdown_kwh': occupied, 'occupancy_provenance_counts': provenance, 'hourly': serial(valid[['hour','building','kwh','occupancy_count','occupancy_status','occupancy_provenance','occupancy_source_file','occupancy_source_timestamp','occupancy_alignment_method','occupancy_observations','occupancy_quality_flags']].tail(500)), 'daily': serial(daily), 'buildings': serial(valid.groupby('building',as_index=False).kwh.sum())}

@app.post('/api/uploads')
async def upload(file: UploadFile = File(...), timestamp_column: str = Form('timestamp'), value_column: str = Form('power'), unit: str = Form('W'), building: str = Form('Uploaded')):
    if unit not in ('W','kW','kWh'): raise HTTPException(422,'Unit must be W, kW, or kWh')
    raw = await file.read()
    if len(raw)>25_000_000: raise HTTPException(413,'CSV limit is 25 MB')
    try: df=pd.read_csv(io.BytesIO(raw))
    except Exception as exc: raise HTTPException(422,f'Invalid CSV: {exc}')
    if timestamp_column not in df or value_column not in df: raise HTTPException(422,'Mapped columns not present')
    numeric_ts=pd.to_numeric(df[timestamp_column],errors='coerce')
    if numeric_ts.notna().mean()>.9:
        ts=pd.to_datetime(numeric_ts,unit='s',errors='coerce',utc=True)
    else:
        ts=pd.to_datetime(df[timestamp_column],errors='coerce',utc=True)
    values=pd.to_numeric(df[value_column],errors='coerce')
    warnings={'invalid_timestamps':int(ts.isna().sum()),'duplicate_timestamps':int(ts.duplicated().sum()),'missing_values':int(values.isna().sum()),'negative_values':int((values<0).sum())}
    clean=pd.DataFrame({'timestamp':ts,'value':values}).dropna().query('value >= 0').drop_duplicates('timestamp').sort_values('timestamp')
    if unit in ('W','kW'):
        delta=(clean.timestamp.shift(-1)-clean.timestamp).dt.total_seconds()
        clean['kwh']=clean.value*(1000 if unit=='kW' else 1)*delta/3_600_000
        clean.loc[~delta.between(1,300),'kwh']=float('nan')
    else: clean['kwh']=clean.value
    clean['hour']=clean.timestamp.dt.tz_convert('Asia/Kolkata').dt.floor('h').dt.tz_localize(None)
    hourly=clean.groupby('hour',as_index=False).kwh.sum(min_count=1)
    hourly['building']=building; hourly['occupancy_status']='UNKNOWN'; hourly['occupancy_count']=float('nan'); hourly['occupancy_provenance']='UNAVAILABLE'; hourly['occupancy_source_file']=None; hourly['occupancy_source_timestamp']=pd.NaT; hourly['occupancy_alignment_method']='none'; hourly['occupancy_observations']=0; hourly['occupancy_quality_flags']='upload has no occupancy file'; hourly['date']=hourly.hour.dt.date.astype(str)
    upload_dir=ROOT/'data/processed/uploads';upload_dir.mkdir(parents=True,exist_ok=True)
    with connection() as con:
        cur=con.execute('INSERT INTO imports(filename,rows,warnings) VALUES(?,?,?)',(file.filename,len(df),json.dumps(warnings)))
        upload_id=cur.lastrowid
        con.execute('INSERT OR IGNORE INTO buildings(name,source) VALUES(?,?)',(building,'CSV upload'))
    hourly.to_parquet(upload_dir/f'{upload_id}.parquet',index=False)
    return {'id':upload_id,'rows':len(df),'valid_hourly_rows':len(hourly),'warnings':warnings}

@app.get('/api/anomalies')
def anomalies(building: str | None=None, limit: int=100):
    with connection() as con:
        rows=con.execute('SELECT * FROM anomalies WHERE (? IS NULL OR building=?) ORDER BY excess_kwh DESC LIMIT ?',(building,building,min(limit,500))).fetchall()
    return [dict(x) for x in rows]

@app.get('/api/recommendations')
def recommendations():
    with connection() as con:
        rows=con.execute('SELECT building,recommendation,COUNT(*) alert_count,SUM(excess_kwh) potential_kwh FROM anomalies GROUP BY building,recommendation ORDER BY potential_kwh DESC').fetchall()
    return [dict(x) for x in rows]

class Intervention(BaseModel):
    building: str
    recommendation: str
    status: str
    action: str
    effective_date: str | None = None

@app.post('/api/interventions')
def create_intervention(item: Intervention):
    if item.status not in ('Proposed','In progress','Completed','Not applicable'): raise HTTPException(422,'Invalid status')
    with connection() as con:
        cur=con.execute('INSERT INTO interventions(building,recommendation,status,action,effective_date) VALUES(?,?,?,?,?)',tuple(item.model_dump().values()))
        return {'id':cur.lastrowid,**item.model_dump()}

@app.get('/api/interventions')
def interventions():
    with connection() as con: return [dict(x) for x in con.execute('SELECT * FROM interventions ORDER BY created_at DESC')]

class StatusUpdate(BaseModel):
    status: str

@app.patch('/api/interventions/{intervention_id}')
def update_intervention(intervention_id: int, item: StatusUpdate):
    if item.status not in ('Proposed','In progress','Completed','Not applicable'): raise HTTPException(422,'Invalid status')
    with connection() as con:
        changed=con.execute('UPDATE interventions SET status=? WHERE id=?',(item.status,intervention_id))
        if changed.rowcount==0: raise HTTPException(404,'Intervention not found')
        return dict(con.execute('SELECT * FROM interventions WHERE id=?',(intervention_id,)).fetchone())

@app.get('/api/impact')
def impact():
    with connection() as con:
        items=[dict(x) for x in con.execute("SELECT * FROM interventions WHERE status='Completed' AND effective_date IS NOT NULL")]
        factor=dict(con.execute('SELECT * FROM emission_factors WHERE id=1').fetchone())
    df=frame(); reports=[]
    for item in items:
        date=pd.Timestamp(item['effective_date']); subset=df[df.building.eq(item['building'])].copy()
        before=subset[subset.hour.lt(date)]; after=subset[subset.hour.ge(date)]
        if before.empty or after.empty: continue
        before=before.assign(weekday=before.hour.dt.day_of_week,hour_num=before.hour.dt.hour)
        after=after.assign(weekday=after.hour.dt.day_of_week,hour_num=after.hour.dt.hour)
        grouped=before.groupby(['weekday','hour_num','occupancy_status']).kwh.mean().rename('expected')
        merged=after.join(grouped,on=['weekday','hour_num','occupancy_status']).dropna(subset=['expected','kwh'])
        baseline=float(merged.expected.sum());actual=float(merged.kwh.sum()); saved=baseline-actual
        reports.append({'intervention_id':item['id'],'building':item['building'],'classification':'estimated','comparable_hours':len(merged),'baseline_kwh':baseline,'actual_kwh':actual,'saved_kwh':saved,'percentage_difference':saved/baseline*100 if baseline else None,'co2_kg':saved*factor['kg_per_kwh']})
    return {'reports':reports,'emission_factor':factor,'note':'Observational estimates; no verified causal savings claim.'}

@app.get('/api/reports')
def reports(): return {'dashboard':dashboard(), 'impact':impact(), 'recommendations':recommendations()}
