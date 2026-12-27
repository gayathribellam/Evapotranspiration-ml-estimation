"""Run from the repository root. All fits precede their evaluation windows."""
import pandas as pd
import numpy as np
import joblib
from xgboost import XGBRegressor
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score, mean_squared_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def prepare():
    raw = pd.read_csv("modis.csv", parse_dates=["Date"])
    et = raw.query("Dataset == 'ET_500m'").set_index("Date").sort_index()
    w = pd.read_csv("weather.csv").replace(-999,np.nan)
    w.index = pd.to_datetime(w.YEAR.astype(str)+w.DOY.astype(str).str.zfill(3),format="%Y%j")
    assert et.index.is_unique and w.index.is_unique and et.aid.nunique()==1
    assert et.Mean.between(et.Minimum,et.Maximum).all()
    days = np.minimum(8, 366+et.index.is_leap_year.astype(int)-et.index.dayofyear)
    assert (et.index[:-1]+pd.to_timedelta(days[:-1],unit="D")==et.index[1:]).all()
    weather = w.drop(columns=["YEAR","DOY"]).loc[et.index.min():]
    weather.columns = ["Temperature","Humidity","Wind","Sunlight"]
    groups = weather.groupby(et.index[et.index.get_indexer(weather.index,method="ffill")])
    assert (groups.count().values==np.array(days)[:,None]).all()
    d = groups.mean()
    d["Days"] = days
    d["ET"] = et.Mean / days
    d["PET"] = raw.query("Dataset=='PET_500m'").set_index("Date").Mean / days
    d.index.name="Date"
    assert d.notna().all().all()
    return d

def features(d):
    x=d[["Temperature","Humidity","Wind","Sunlight"]].copy()
    for k in (1,2,3):
        angle=2*np.pi*k*(d.index.dayofyear-1)/365.25
        x[f"sin{k}"]=np.sin(angle)
        x[f"cos{k}"]=np.cos(angle)
    return x

def run():
    d=prepare()
    x=features(d)
    models={"XGBoost":XGBRegressor(n_estimators=150,max_depth=2,learning_rate=.04,n_jobs=2,random_state=42),"Ridge":make_pipeline(StandardScaler(),Ridge(alpha=3)),
            "Random forest":RandomForestRegressor(n_estimators=300,min_samples_leaf=3,random_state=42),
            "Extra trees":ExtraTreesRegressor(n_estimators=300,min_samples_leaf=3,random_state=42),
            "Gradient boosting":GradientBoostingRegressor(max_depth=2,n_estimators=120,learning_rate=.04,random_state=42)}
    scores=[]
    for start in [2014,2017]:
        train=d.index.year<start
        test=(d.index.year>=start)&(d.index.year<start+3)
        y=d.ET[train]
        out=d.loc[test,["ET"]].copy()
        out["Seasonal mean"]=y.groupby(y.index.dayofyear).mean().loc[out.index.dayofyear].values
        for name,model in models.items():
            model.fit(x[train],y)
            out[name]=model.predict(x[test])
        for name in out.columns[1:]:
            p=out[name]
            scores.append([start,name,r2_score(out.ET,p),mean_absolute_error(out.ET,p),np.sqrt(mean_squared_error(out.ET,p)),(p-out.ET).mean()])
        if start==2014:
            best=min(scores,key=lambda a:a[4])[1]
    print(best)
    metrics=pd.DataFrame(scores,columns=["Start","Model","R2","MAE","RMSE","Bias"])
    print(metrics.round(4).to_string(index=False))
    metrics.to_csv("scores.csv",index=False)
    out.to_csv("predictions.csv")
    d.to_csv("periods.csv")
    joblib.dump(models[best],"model.joblib")
    from report import render
    render(d,out,metrics,best)

if __name__=="__main__":
    run()

