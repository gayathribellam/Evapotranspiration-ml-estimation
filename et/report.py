import json
import joblib
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def render(d, out, s, best):
    teal, orange, blue = "#00796c", "#e17138", "#435788"
    test = s[s.Start == 2017].set_index("Model").sort_values("RMSE")
    r = test.loc[best]
    err = out[best] - out.ET
    monthly = d.ET.groupby(d.index.month).mean()
    worst = err.abs().groupby(err.index.month).mean().idxmax()
    months = [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ]
    html = [
        """<!doctype html><meta charset=utf-8><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Italy | Evapotranspiration</title><style>
body{background:#eff3ef;color:#153b39;font:16px/1.55 system-ui;margin:0}main{max-width:1100px;margin:auto;padding:3vw}
header{background:#093e3a;color:white;padding:5%;border-radius:20px}h1{font-size:clamp(30px,5vw,56px);line-height:1.1;margin:15px 0}small{letter-spacing:2px;color:#9fe0ca}
section{background:white;border-radius:16px;margin:20px 0;padding:3%;overflow:auto}h2{margin:0}b{color:#a1e6c6;font-size:26px}table{width:100%;border-collapse:collapse;text-align:right}td,th{padding:9px;border-bottom:1px solid #ddd}th:first-child{text-align:left}tr:hover{background:#e5f4ef}p{max-width:82ch}nav{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0}nav a{background:#fff;border-radius:18px;padding:8px 15px;color:#075e53;font-weight:600;text-decoration:none}nav a:hover{background:#c5e7dc}.chapter{padding:26px 0 0}.chapter small{color:#00675e;letter-spacing:1px}.chapter h2{font-size:clamp(24px,3vw,34px)}section h2{font-size:21px}@media(max-width:600px){section{padding:14px}body{font-size:14px}}</style><main>""",
        f"""<header><small>ITALY &nbsp; / &nbsp; MODIS + POWER &nbsp; / &nbsp; 2004–2019</small>
    <h1>Evapotranspiration across seasons</h1>
    {best} reduced RMSE by {100 * (1 - r.RMSE / test.loc["Seasonal mean", "RMSE"]):.1f}% against the historical average for each period of the year.
    <p><b>{r.R2:.4f}</b> R²　 <b>{r.MAE:.3f}</b> MAE　 <b>{r.RMSE:.3f}</b> RMSE</p>
    Held out • 2017–2019 • {len(out)} periods • errors in mm/day</header>""",
    ]

    def panel(title, caption, fig):
        fig.update_layout(
            template="plotly_white",
            height=520 if fig.layout.updatemenus else 420,
            margin={
                "l": 55,
                "r": 25,
                "t": 70,
                "b": 135 if fig.layout.updatemenus else 55,
            },
            legend={"orientation": "h", "y": 1.14},
            font={"color": "#153b39"},
            hovermode="closest",
        )
        html.append(
            f"<section><h2>{title}</h2><p>{caption}</p>"
            + fig.to_html(
                div_id=f"chart-{len(html)}",
                full_html=False,
                include_plotlyjs=not any("plotly-graph-div" in item for item in html),
                config={"displaylogo": False, "responsive": True},
            )
            + "</section>"
        )

    def lines(data):
        f = go.Figure()
        for col, c in zip(data, [teal, orange, blue]):
            f.add_scatter(
                x=data.index, y=data[col], name=col, line={"color": c, "width": 2}
            )
        return f.update_layout(hovermode="x unified", yaxis_title="mm/day")

    import numpy as np
    from sklearn.linear_model import Ridge
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    from .features import features

    from .paths import MODEL, SITE, TEMPLATE

    ridge = joblib.load(MODEL)
    scaler, reg = ridge.steps[0][1], ridge.steps[1][1]
    names = list(ridge.feature_names_in_[:4])
    training = d.loc[:"2016", names]
    example = d.loc["2018-06", names].iloc[0]
    params = {
        "names": names,
        "mean": scaler.mean_.tolist(),
        "scale": scaler.scale_.tolist(),
        "coef": reg.coef_.tolist(),
        "intercept": float(reg.intercept_),
        "low": training.min().tolist(),
        "high": training.max().tolist(),
        "example": {
            "date": str(example.name.date()),
            "weather": example.round(3).tolist(),
        },
    }
    template = TEMPLATE.read_text(encoding="utf8")
    html.append(TEMPLATE.with_name("tabs.html").read_text(encoding="utf8"))

    def begin_tab(key):
        html.append(
            f'<div role="tabpanel" id="panel-{key}" aria-labelledby="tab-{key}" tabindex="0">'
        )

    begin_tab("eda")

    def chapter(anchor, title, detail):
        html.append(
            f'<div id="{anchor}" class="chapter"><small>{detail}</small><h2>{title}</h2></div>'
        )

    train = d.loc[:"2013"]
    m = train.groupby(train.index.month).mean()
    m.index = months
    chapter(
        "summer",
        "Why does ET fall while July gets hotter?",
        "EXPLORATION · 415 TRAINING PERIODS · 2004–2013",
    )
    panel(
        "June and July peak at different times",
        "Actual ET falls from 2.84 to 2.70 mm/day as potential ET rises from 6.89 to 7.43. Select a legend entry to hide a series. Rainfall and soil moisture would help explain the gap.",
        lines(m[["ET", "PET"]]).update_traces(mode="lines+markers"),
    )
    summer = train[
        train.Temperature.between(18, 22) & train.index.month.isin([6, 7, 8])
    ]
    box = go.Figure()
    for i, color in zip([6, 7, 8], [teal, blue, orange]):
        part = summer[summer.index.month == i]
        box.add_box(
            y=part.ET,
            name=f"{months[i - 1]} ({len(part)})",
            boxpoints="all",
            marker_color=color,
            boxmean=True,
            text=part.index.strftime("%d %b %Y"),
        )
    panel(
        "What if temperatures are similar?",
        "At 18–22°C, June averages 2.98 mm/day and August 2.12. The counts below show the unequal sample sizes. Other weather conditions also vary.",
        box.update_layout(showlegend=False, yaxis_title="ET (mm/day)"),
    )
    loop = go.Figure(
        go.Scatter(
            x=m.Temperature,
            y=m.ET,
            text=months,
            mode="lines+markers+text",
            textposition="top center",
            line_color=teal,
            cliponaxis=False,
            hovertemplate="%{text} · %{x:.1f}°C · %{y:.2f} mm/day<extra></extra>",
        )
    )
    panel(
        "Follow the year from January to December",
        "April and October are close in temperature, yet April loses almost twice as much water. The month gives us information that temperature alone misses.",
        loop.update_layout(
            xaxis_title="Temperature (°C)",
            yaxis_title="ET (mm/day)",
            yaxis_range=[0.45, 3.25],
        ),
    )

    chapter(
        "weather",
        "Does humidity matter?",
        "TRAINING DATA · SAME CALENDAR PERIOD ACROSS YEARS",
    )
    cols = ["Temperature", "Humidity", "Wind", "Sunlight"]
    a = train - train.groupby(train.index.dayofyear).transform("mean")
    bars = go.Figure()
    for name, frame, color in [
        ("All periods", train, blue),
        ("Seasonally adjusted", a, teal),
    ]:
        bars.add_bar(
            name=name,
            y=cols,
            x=frame.corr().ET[cols],
            orientation="h",
            marker_color=color,
            hovertemplate="%{y} · %{x:.3f}<extra>%{fullData.name}</extra>",
        )
    panel(
        "The humidity correlation almost disappears",
        "Subtract each calendar period’s usual value from both ET and the weather measurements. The humidity correlation changes from −0.766 to +0.007. Does that hold in every season?",
        bars.update_layout(
            xaxis_title="Pearson correlation with ET",
            xaxis_range=[-1, 1],
            yaxis_automargin=True,
        ),
    )
    seasons = ["Winter", "Spring", "Summer", "Autumn"]
    groups = [a[(a.index.month % 12) // 3 == i] for i in range(4)]
    z = [g.corr().ET[cols].values for g in groups]
    panel(
        "Spring and autumn point in opposite directions",
        "Humidity and ET departures move together in autumn (+0.41) and in opposite directions in spring (−0.25). These associations cannot establish cause.",
        go.Figure(
            go.Heatmap(
                z=z,
                x=cols,
                y=seasons,
                zmin=-1,
                zmax=1,
                colorscale=[orange, "#fafafa", teal],
                texttemplate="%{z:.2f}",
                hovertemplate="%{y} · %{x} · %{z:.3f}<extra></extra>",
            )
        ),
    )
    scatter = go.Figure()
    for k in cols:
        for name, g, color in zip(seasons, groups, [blue, teal, orange, "#993f70"]):
            scatter.add_scatter(
                x=g[k],
                y=g.ET,
                name=name,
                mode="markers",
                visible=k == "Humidity",
                marker={"color": color, "opacity": 0.65},
                text=g.index.strftime("%d %b %Y"),
                hovertemplate="%{text}<br>Weather difference %{x:.2f}<br>ET difference %{y:.2f}<extra>%{fullData.name}</extra>",
            )
    buttons = [
        {
            "label": k,
            "method": "update",
            "args": [
                {"visible": [j // 4 == i for j in range(16)]},
                {"xaxis.title.text": k + " difference (" + unit + ")"},
            ],
        }
        for i, (k, unit) in enumerate(
            zip(cols, ["°C", "percentage points", "m/s", "MJ/m²/day"])
        )
    ]
    panel(
        "Explore the individual periods",
        "Choose a variable below. Double-click a season in the legend to isolate it. Zero marks the usual value for that time of year.",
        scatter.update_layout(
            updatemenus=[
                {"buttons": buttons, "active": 1, "x": 0, "y": -0.24, "xanchor": "left"}
            ],
            margin_b=120,
            xaxis_title="Humidity difference (percentage points)",
            yaxis_title="ET difference (mm/day)",
        ),
    )

    matrix = (
        d[d.index.year >= 2005]
        .ET.groupby(
            [d.index.year[d.index.year >= 2005], d.index.month[d.index.year >= 2005]]
        )
        .mean()
        .unstack()
    )
    chapter("record", "Explore the full record", "DESCRIPTIVE · ALL 691 PERIODS")
    panel(
        "The seasonal cycle",
        f"Mean ET peaks in {months[monthly.idxmax() - 1]} at {monthly.max():.2f} mm/day. Cells average periods by start month. The partial year 2004 is omitted.",
        go.Figure(
            go.Heatmap(
                z=matrix.values,
                x=months,
                y=matrix.index,
                colorscale=["#faf0d9", "#7bc6af", "#005651"],
                colorbar_title="mm/day",
                hovertemplate="%{x} %{y}: %{z:.2f}<extra></extra>",
            )
        ),
    )
    panel(
        "Actual and potential ET",
        "Potential ET describes evaporative demand. It is shown for context and excluded from training. All 691 periods have complete daily weather coverage. Short year-end totals are divided by their actual duration.",
        lines(d[["ET", "PET"]]),
    )
    corr = d.drop(columns="Days").corr()
    panel(
        "Weather relationships",
        "Pearson correlations across all periods include shared seasonality. Strong associations can reflect the calendar. PET and ET are satellite products, while weather comes from one point.",
        go.Figure(
            go.Heatmap(
                z=corr.values,
                x=corr.columns,
                y=corr.columns,
                texttemplate="%{z:.2f}",
                zmin=-1,
                zmax=1,
                colorscale=[orange, "#fff", teal],
            )
        ),
    )
    panel(
        "Temperature and water loss",
        "Each point represents one composite. Compare similar temperatures across humidity levels to explore the spread in ET.",
        px.scatter(
            d.reset_index(),
            x="Temperature",
            y="ET",
            color="Humidity",
            hover_data=["Date", "Wind", "Sunlight"],
            labels={
                "ET": "ET (mm/day)",
                "Temperature": "Temperature (°C)",
                "Humidity": "RH (%)",
            },
            color_continuous_scale="Viridis",
        ),
    )
    html.append("</div>")
    begin_tab("features")
    chapter(
        "calendar",
        "How does a date become a feature?",
        "FEATURE ENGINEERING · ANNUAL CYCLE",
    )
    cycle = features(d.loc["2012"])
    wave = go.Figure()
    for col, color in [("sin1", teal), ("cos1", blue)]:
        wave.add_scatter(x=cycle.index, y=cycle[col], name=col, line_color=color)
    panel(
        "December and January are neighbours",
        "The curves repeat each year. They keep dates near New Year close together. Two more sine and cosine pairs capture shorter seasonal patterns.",
        wave.update_layout(yaxis_title="Feature value"),
    )
    chapter(
        "features",
        "Which weather variables improve estimates?",
        "VALIDATION · 2014–2016",
    )
    X = features(d.loc[:"2016"])

    def rmse(x):
        fit = make_pipeline(StandardScaler(), Ridge(alpha=3)).fit(
            x.loc[:"2013"], train.ET
        )
        return np.sqrt(
            np.mean((fit.predict(x.loc["2014":]) - d.ET.loc["2014":"2016"]) ** 2)
        )

    errors = {
        "Weather only": rmse(X[cols]),
        "Calendar only": rmse(X.drop(columns=cols)),
        "All inputs": rmse(X),
    }
    errors.update({"Without " + k.lower(): rmse(X.drop(columns=k)) for k in cols})
    values = pd.Series(errors).sort_values(ascending=False)
    panel(
        "Remove one input and retrain Ridge",
        "Removing humidity raises RMSE from 0.1232 to 0.1461. Removing wind changes it by less than 0.00001. Hover for six decimal places. Lower is better.",
        go.Figure(
            go.Bar(
                y=values.index,
                x=values.values,
                orientation="h",
                marker_color=[
                    teal
                    if k == "All inputs"
                    else orange
                    if k == "Without humidity"
                    else blue
                    for k in values.index
                ],
                hovertemplate="%{y} · %{x:.6f}<extra></extra>",
            )
        ).update_layout(yaxis_automargin=True, xaxis_title="Validation RMSE (mm/day)"),
    )
    html.append("</div>")
    begin_tab("training")
    chapter(
        "validation",
        "Which model should we choose?",
        "FIT · 2004–2013  /  VALIDATE · 2014–2016",
    )
    val = s[s.Start == 2014].set_index("Model").sort_values("RMSE")
    ranking = val.iloc[::-1]
    panel(
        "Compare models on the same 138 validation periods",
        "We trained five regressors on 415 periods and compared them with the historical seasonal mean. Lower RMSE is better. The highlighted model advances to evaluation.",
        go.Figure(
            go.Bar(
                y=ranking.index,
                x=ranking.RMSE,
                orientation="h",
                marker_color=[teal if k == best else blue for k in ranking.index],
                texttemplate="%{x:.4f}",
                hovertemplate="%{y} · %{x:.4f}<extra></extra>",
            )
        ).update_layout(yaxis_automargin=True, xaxis_title="Validation RMSE (mm/day)"),
    )
    html.append(
        "<section><h2>Why Ridge?</h2><p>Random forest has the lowest mean absolute error. Ridge has the lowest RMSE, our selection metric because it gives larger errors more weight. The next step is to refit through 2016.</p>"
        + val.to_html(float_format=lambda v: f"{v:.4f}", border=0)
        + "</section>"
    )
    html.append("</div>")
    begin_tab("evaluation")
    chapter("results", "How well does the model generalize?", "HELD OUT · 2017–2019")
    annual = (out[[best, "Seasonal mean"]].sub(out.ET, axis=0) ** 2).groupby(
        out.index.year
    ).mean() ** 0.5
    fig = go.Figure()
    for k, color in zip(annual.columns, [teal, blue]):
        fig.add_bar(
            name=k,
            x=annual.index.astype(str),
            y=annual[k],
            marker_color=color,
            texttemplate="%{y:.3f}",
        )
    panel(
        "Ridge beats the seasonal average in all three years",
        "The largest improvement comes in 2019. Each bar measures error within a single test year.",
        fig.update_layout(xaxis_type="category", yaxis_title="RMSE (mm/day)"),
    )
    bias = go.Figure()
    for name, series, color in [
        ("Signed bias", err, blue),
        ("Absolute error", err.abs(), orange),
    ]:
        bias.add_bar(
            name=name,
            x=months,
            y=series.groupby(series.index.month).mean(),
            marker_color=color,
        )
    panel(
        "Is the model consistently too high or too low?",
        "August has the largest mean absolute error at 0.212 mm/day. Negative bias indicates underestimation. Errors of opposite signs can cancel in the blue bars.",
        bias.update_layout(yaxis_title="Mean error (mm/day)"),
    )

    panel(
        "Tracking the satellite estimates",
        f"Solid teal shows the regional MODIS mean. The largest absolute error was {err.abs().max():.2f} mm/day for the period starting {err.abs().idxmax():%d %b %Y}. Drag to zoom and double-click to reset.",
        lines(out[["ET", best]]),
    )
    html.append(
        "<section><h2>Model comparison</h2><p>Selected by 2014–16 validation RMSE. Scores below use only 2017–19. Negative bias means underestimation.</p>"
        + test.to_html(float_format=lambda v: f"{v:.4f}", border=0)
        + "</section>"
    )
    panel(
        "When errors grow",
        f"{months[worst - 1]} had the largest mean absolute error. Each dot is a prediction minus its satellite estimate.",
        px.box(
            x=[months[i - 1] for i in out.index.month],
            y=err.values,
            points="all",
            labels={"x": "Period start", "y": "Error (mm/day)"},
            color_discrete_sequence=[orange],
        ).add_hline(y=0, line_dash="dot"),
    )
    html.append("</div>")
    begin_tab("prediction")
    html.append(template.replace("__RIDGE__", json.dumps(params, allow_nan=False)))
    html.append("</div>")
    html.append(
        "<p>Regional satellite estimates compared with same-period weather at 43.77°N, 11.25°E. This evaluates historical estimation at one region. Field-level accuracy and future forecasts remain untested.</p></main>"
    )
    SITE.write_text("".join(html), encoding="utf8")

