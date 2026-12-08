from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/raw/iblend/extracted'
MAPPING = {'Academic': 'ACB', 'Boys_main': 'BH', 'Girls_main': 'GH', 'Facilities': 'SRB', 'Lecture': 'LCB', 'Library': 'LB', 'Mess': 'DB'}
TZ = 'Asia/Kolkata'

def energy_from_power(frame):
    frame = frame.sort_values('timestamp').drop_duplicates('timestamp').copy()
    frame['next_timestamp'] = frame.timestamp.shift(-1)
    frame['seconds'] = frame.next_timestamp - frame.timestamp
    # Intervals beyond 5 minutes are gaps, not measured energy.
    frame['valid_interval'] = frame.seconds.between(1, 300) & frame.power.ge(0) & frame.power.notna()
    frame['kwh'] = np.where(frame.valid_interval, frame.power * frame.seconds / 3_600_000, np.nan)
    return frame

def preprocess():
    source = pd.read_csv(RAW / 'energy_dataset/all_buildings_power.csv', na_values=['NA'])
    outputs = []
    for column, occupancy_file in MAPPING.items():
        power = source[['timestamp', column]].rename(columns={column: 'power'})
        power = energy_from_power(power)
        power['hour'] = pd.to_datetime(power.timestamp, unit='s', utc=True).dt.tz_convert(TZ).dt.floor('h')
        hourly = power.groupby('hour', observed=True).agg(kwh=('kwh', lambda x: x.sum(min_count=1)), samples=('power', 'count'), valid_samples=('valid_interval', 'sum')).reset_index()
        hourly['building'] = column
        occupancy = pd.read_csv(RAW / f'IIITD_occupancy_dataset/{occupancy_file}.csv')
        occupancy['source_time'] = pd.to_datetime(occupancy.timestamp, unit='s', utc=True, errors='coerce').dt.tz_convert(TZ)
        occupancy['hour'] = occupancy.source_time.dt.floor('h')
        occupancy['occupancy_count'] = pd.to_numeric(occupancy.occupancy_count, errors='coerce')
        occupancy['valid'] = occupancy.source_time.notna() & occupancy.occupancy_count.ge(0)
        valid = occupancy[occupancy.valid]
        grouped = valid.groupby('hour', observed=True).agg(occupancy_count=('occupancy_count','mean'), occupancy_observations=('occupancy_count','size'), occupancy_source_timestamp=('source_time','max')).reset_index()
        hourly = hourly.merge(grouped, how='left', on='hour')
        first, last = valid.hour.min(), valid.hour.max()
        in_coverage = hourly.hour.between(first, last)
        hourly['occupancy_provenance'] = np.select([hourly.occupancy_observations.notna(), in_coverage], ['OBSERVED','MISSING'], default='UNAVAILABLE')
        hourly['occupancy_source_file'] = f'IIITD_occupancy_dataset/{occupancy_file}.csv'
        hourly['occupancy_alignment_method'] = np.where(hourly.occupancy_provenance.eq('OBSERVED'),'same Asia/Kolkata hour','none')
        hourly['occupancy_quality_flags'] = np.where(hourly.occupancy_provenance.eq('MISSING'),'expected coverage; no valid hourly reading','')
        hourly['occupancy_observations'] = hourly.occupancy_observations.fillna(0).astype(int)
        hourly['occupancy_status'] = np.where(hourly.occupancy_provenance.ne('OBSERVED'), 'UNKNOWN', np.where(hourly.occupancy_count.eq(0), 'UNOCCUPIED', 'OCCUPIED'))
        outputs.append(hourly)
    result = pd.concat(outputs, ignore_index=True)
    result['hour'] = result.hour.dt.tz_localize(None)
    result['occupancy_source_timestamp'] = result.occupancy_source_timestamp.dt.tz_localize(None)
    result['date'] = result.hour.dt.date.astype(str)
    calendar = pd.concat([pd.read_csv(p) for p in sorted((RAW / 'iiitd_calender_schedule').glob('*.csv'))], ignore_index=True)
    calendar = calendar.rename(columns={'Date': 'date'})
    result = result.merge(calendar[['date', 'working_day', 'activity']], on='date', how='left')
    target = ROOT / 'data/processed/hourly.parquet'; target.parent.mkdir(parents=True, exist_ok=True)
    result.to_parquet(target, index=False)
    print(f'{len(result)} hourly rows; {result.occupancy_status.value_counts().to_dict()}')
    return result

if __name__ == '__main__': preprocess()
