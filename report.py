import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

def render(d,out,s,best):
    teal,orange,blue="#00796c","#e17138","#435788"
    test=s[s.Start==2017].set_index("Model").sort_values("RMSE")
    r=test.loc[best]
    err=out[best]-out.ET
    monthly=d.ET.groupby(d.index.month).mean()
    worst=err.abs().groupby(err.index.month).mean().idxmax()
    months="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    html=['''<!doctype html><meta charset=utf-8><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Italy | Evapotranspiration</title><style>
body{background:#eff3ef;color:#153b39;font:16px/1.55 system-ui;margin:0}main{max-width:1100px;margin:auto;padding:3vw}
header{background:#093e3a;color:white;padding:5%;border-radius:20px}h1{font-size:clamp(30px,5vw,56px);line-height:1.1;margin:15px 0}small{letter-spacing:2px;color:#9fe0ca}
section{background:white;border-radius:16px;margin:20px 0;padding:3%;overflow:auto}h2{margin:0}b{color:#a1e6c6;font-size:26px}table{width:100%;border-collapse:collapse;text-align:right}td,th{padding:9px;border-bottom:1px solid #ddd}th:first-child{text-align:left}tr:hover{background:#e5f4ef}p{max-width:82ch}</style><main>''',
    f"""<header><small>ITALY &nbsp; / &nbsp; MODIS + POWER &nbsp; / &nbsp; 2004–2019</small>
    <h1>Evapotranspiration across seasons</h1>
    {best} reduced RMSE by {100*(1-r.RMSE/test.loc['Seasonal mean','RMSE']):.1f}% against the historical average for each period of the year.
    <p><b>{r.R2:.4f}</b> R²　 <b>{r.MAE:.3f}</b> MAE　 <b>{r.RMSE:.3f}</b> RMSE</p>
    Held out • 2017–2019 • {len(out)} periods • errors in mm/day</header>"""]
    def panel(title,caption,fig):
        fig.update_layout(template="plotly_white",height=390,margin=dict(l=55,r=25,t=45,b=50),
                          legend=dict(orientation="h",y=1.14),font=dict(color="#153b39"),hovermode="closest")
        html.append(f"<section><h2>{title}</h2><p>{caption}</p>"+fig.to_html(full_html=False,include_plotlyjs=len(html)==2,config={"displaylogo":False,"responsive":True})+"</section>")
    def lines(data):
        f=go.Figure()
        for col,c in zip(data,[teal,orange,blue]):
            f.add_scatter(x=data.index,y=data[col],name=col,line=dict(color=c,width=2))
        return f.update_layout(hovermode="x unified",yaxis_title="mm/day")
    panel("01　Tracking the satellite estimates",f"Solid teal shows the regional MODIS mean. The largest absolute error was {err.abs().max():.2f} mm/day for the period starting {err.abs().idxmax():%d %b %Y}. Drag to zoom and double-click to reset.",lines(out[["ET",best]]))
    html.append("<section><h2>02　Model comparison</h2><p>Selected by 2014–16 validation RMSE. Scores below use only 2017–19. Negative bias means underestimation.</p>"+test.to_html(float_format=lambda v:f"{v:.4f}",border=0)+"</section>")
    panel("03　When errors grow",f"{months[worst-1]} had the largest mean absolute error. Each dot is a prediction minus its satellite estimate.",px.box(x=[months[i-1] for i in out.index.month],y=err.values,points="all",labels={"x":"Period start","y":"Error (mm/day)"},color_discrete_sequence=[orange]).add_hline(y=0,line_dash="dot"))
    matrix=d[d.index.year>=2005].ET.groupby([d.index.year[d.index.year>=2005],d.index.month[d.index.year>=2005]]).mean().unstack()
    panel("04　The seasonal cycle",f"Mean ET peaks in {months[monthly.idxmax()-1]} at {monthly.max():.2f} mm/day. Cells average periods by start month. The partial year 2004 is omitted.",go.Figure(go.Heatmap(z=matrix.values,x=months,y=matrix.index,colorscale=["#faf0d9","#7bc6af","#005651"],colorbar_title="mm/day",hovertemplate="%{x} %{y}: %{z:.2f}<extra></extra>")))
    panel("05　Actual and potential ET","Potential ET describes evaporative demand. It is shown for context and excluded from training. All 691 periods have complete daily weather coverage. Short year-end totals are divided by their actual duration.",lines(d[["ET","PET"]]))
    corr=d.drop(columns="Days").corr()
    panel("06　Weather relationships","Pearson correlations across all periods include shared seasonality. Strong associations can reflect the calendar. PET and ET are satellite products, while weather comes from one point.",go.Figure(go.Heatmap(z=corr.values,x=corr.columns,y=corr.columns,texttemplate="%{z:.2f}",zmin=-1,zmax=1,colorscale=[orange,"#fff",teal])))
    panel("07　Temperature and water loss","Each point represents one composite. Compare similar temperatures across humidity levels to explore the spread in ET.",px.scatter(d.reset_index(),x="Temperature",y="ET",color="Humidity",hover_data=["Date","Wind","Sunlight"],labels={"ET":"ET (mm/day)","Temperature":"Temperature (°C)","Humidity":"RH (%)"},color_continuous_scale="Viridis"))
    html.append("<p>Regional satellite estimates compared with same-period weather at 43.77°N, 11.25°E. This evaluates historical estimation at one region. Field-level accuracy and future forecasts remain untested.</p></main>")
    open("docs/index.html","w",encoding="utf8").write("".join(html))

