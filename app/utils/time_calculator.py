import pandas as pd
from datetime import timedelta
import pytz

# a bunch of functions to compute uptime/downtime metrics.
# Warning: could probably simplify this a lot, but leaving as-is for clarity.

def interpolate_status(obs, start, end):
    if len(obs) == 0:
        # no data, assume downtime
        return 0, (end - start).total_seconds() / 60

    obs = obs.sort_values("timestamp_utc")

    if len(obs) == 1:
        duration = (end - start).total_seconds() / 60
        if obs.iloc[0]['status'] == "active":
            return duration, 0
        return 0, duration

    uptime = downtime = 0

    # first gap
    first = obs.iloc[0]
    if first['timestamp_utc'] > start:
        dur = (first['timestamp_utc'] - start).total_seconds() / 60
        if first['status'] == "active":
            uptime += dur
        else:
            downtime += dur

    for i in range(len(obs) - 1):
        cur, nxt = obs.iloc[i], obs.iloc[i+1]
        dur = (nxt['timestamp_utc'] - cur['timestamp_utc']).total_seconds() / 60
        if cur['status'] == "active":
            uptime += dur
        else:
            downtime += dur

    last = obs.iloc[-1]
    if last['timestamp_utc'] < end:
        dur = (end - last['timestamp_utc']).total_seconds() / 60
        if last['status'] == "active":
            uptime += dur
        else:
            downtime += dur

    return uptime, downtime

def calculate_store_metrics(store_id, df_status, df_hours, tz_str, now):
    tz = pytz.timezone(tz_str)

    one_hr = now - timedelta(hours=1)
    one_day = now - timedelta(days=1)
    one_week = now - timedelta(days=7)

    obs = df_status[df_status['store_id'] == store_id].copy()
    obs['timestamp_utc'] = pd.to_datetime(obs['timestamp_utc'])
    if len(obs) > 0 and obs['timestamp_utc'].dt.tz is None:
        obs['timestamp_utc'] = obs['timestamp_utc'].dt.tz_localize(pytz.UTC)

    up1 = down1 = up24 = down24 = up7 = down7 = 0

    for back in range(7):
        day_start = now - timedelta(days=back)
        day_end = day_start + timedelta(days=1) if back > 0 else now

        local_start = day_start.astimezone(tz)
        dow = local_start.weekday()

        todays_hours = df_hours[(df_hours['store_id'] == store_id) & (df_hours['day_of_week'] == dow)]

        if todays_hours.empty:
            # assume always open if no data (hacky)
            business_start = local_start.replace(hour=0, minute=0, second=0)
            business_end = local_start.replace(hour=23, minute=59, second=59)
            vals = _process_period(business_start, business_end, obs, now, one_hr, one_day, one_week, back)
            up1 += vals[0]; down1 += vals[1]
            up24 += vals[2]; down24 += vals[3]
            up7 += vals[4]; down7 += vals[5]
        else:
            for _, h in todays_hours.iterrows():
                start = local_start.replace(hour=int(h['start_time_local'].split(":")[0]),
                                            minute=int(h['start_time_local'].split(":")[1]))
                end = local_start.replace(hour=int(h['end_time_local'].split(":")[0]),
                                          minute=int(h['end_time_local'].split(":")[1]))
                vals = _process_period(start, end, obs, now, one_hr, one_day, one_week, back)
                up1 += vals[0]; down1 += vals[1]
                up24 += vals[2]; down24 += vals[3]
                up7 += vals[4]; down7 += vals[5]

    return {
        "store_id": store_id,
        "uptime_last_hour": round(up1, 2),
        "downtime_last_hour": round(down1, 2),
        "uptime_last_day": round(up24, 2),
        "downtime_last_day": round(down24, 2),
        "uptime_last_week": round(up7, 2),
        "downtime_last_week": round(down7, 2),
    }

def _process_period(start, end, obs, now, hr_ago, day_ago, wk_ago, back):
    start_utc, end_utc = start.astimezone(pytz.UTC), end.astimezone(pytz.UTC)
    u1=d1=u24=d24=u7=d7=0

    if back == 0 and end_utc > hr_ago:
        hr_start = max(start_utc, hr_ago)
        slice = obs[(obs['timestamp_utc'] >= hr_start) & (obs['timestamp_utc'] <= end_utc)]
        u, d = interpolate_status(slice, hr_start, end_utc)
        u1 += u; d1 += d

    if end_utc > day_ago:
        d_start = max(start_utc, day_ago)
        slice = obs[(obs['timestamp_utc'] >= d_start) & (obs['timestamp_utc'] <= end_utc)]
        u, d = interpolate_status(slice, d_start, end_utc)
        u24 += u/60; d24 += d/60

    if end_utc > wk_ago:
        w_start = max(start_utc, wk_ago)
        slice = obs[(obs['timestamp_utc'] >= w_start) & (obs['timestamp_utc'] <= end_utc)]
        u, d = interpolate_status(slice, w_start, end_utc)
        u7 += u/60; d7 += d/60

    return u1,d1,u24,d24,u7,d7
