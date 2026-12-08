# I-BLEND data audit

All four original ZIPs were present, had the exact previously reported byte sizes and SHA-256 values, and passed `ZipFile.testzip()`. See `data/metadata/iblend_manifest.json` for the file-level record, archive members, schemas, ranges, missing intervals and duplicate counts. The extracted files are under `data/raw/iblend/extracted/`; original archives remain untouched.

The energy README states Unix timestamps, Asia/Kolkata (+05:30), and power in watts. The occupancy README maps ACB Academic, BH Boys dormitory, DB Dining, GH Girls dormitory, LB Library, LCB Lecture and SRB Facilities. `all_buildings_power.csv` has 2,310,568 minute rows from 10 Aug 2013 to 31 Dec 2017 local time, with 632 estimated absent minute slots and no duplicate timestamps. Individual meter files have additional missing periods; the manifest records each. Occupancy begins in February 2014 (Facilities in July 2014) and ends in November 2017, at approximately ten-minute intervals. The calendar covers August 2013 through December 2017. Weather comparison begins in 2018 and does not overlap.

Preprocessing yielded 269,640 hourly building rows: 204,042 with observed positive occupancy and 65,598 with unknown occupancy. There are no observed zero-occupancy hourly rows. This restricts evaluation of the product's primary zero-occupancy use case. Gaps over five minutes are not integrated. The dataset has no confirmed waste labels or documented intervention outcomes.

The provenance pass splits the 65,598 unknown rows into 20,465 MISSING within source coverage and 45,133 UNAVAILABLE outside coverage. No hourly row is currently classified UNALIGNED because the source timestamps are usable and the join uses the same local hour.
