import os
from pathlib import Path
import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

INPUT_CSV_PATH = r"g:\大三内容\数据分析与可视化实践\大作业\cleandata\air_pollution_china.csv"
OUTPUT_DIR = Path(r"g:\大三内容\数据分析与可视化实践\大作业\output")
FIG_DIR = OUTPUT_DIR / "figures"
REPORT_PATH = OUTPUT_DIR / "report_draft.md"
SUMMARY_PATH = OUTPUT_DIR / "report_summary.txt"

sns.set_theme(style="whitegrid")

from matplotlib import font_manager
CN_FONTS = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "Source Han Sans SC", "WenQuanYi Zen Hei", "Arial Unicode MS"]

def setup_cn_fonts():
    available = {f.name for f in font_manager.fontManager.ttflist}
    for name in CN_FONTS:
        if name in available:
            plt.rcParams["font.sans-serif"] = [name]
            plt.rcParams["font.family"] = "sans-serif"
            plt.rcParams["axes.unicode_minus"] = False
            break

from matplotlib import font_manager
CN_FONTS = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "Source Han Sans SC", "WenQuanYi Zen Hei", "Arial Unicode MS"]

def setup_cn_fonts():
    available = {f.name for f in font_manager.fontManager.ttflist}
    for name in CN_FONTS:
        if name in available:
            plt.rcParams["font.sans-serif"] = [name]
            plt.rcParams["font.family"] = "sans-serif"
            plt.rcParams["axes.unicode_minus"] = False
            break

from matplotlib import font_manager
CN_FONTS = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "Source Han Sans SC", "WenQuanYi Zen Hei", "Arial Unicode MS"]

def setup_cn_fonts():
    available = {f.name for f in font_manager.fontManager.ttflist}
    for name in CN_FONTS:
        if name in available:
            plt.rcParams["font.sans-serif"] = [name]
            plt.rcParams["font.family"] = "sans-serif"
            plt.rcParams["axes.unicode_minus"] = False
            break

from matplotlib import font_manager
CN_FONTS = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "Source Han Sans SC", "WenQuanYi Zen Hei", "Arial Unicode MS"]

def setup_cn_fonts():
    available = {f.name for f in font_manager.fontManager.ttflist}
    for name in CN_FONTS:
        if name in available:
            plt.rcParams["font.sans-serif"] = [name]
            plt.rcParams["font.family"] = "sans-serif"
            plt.rcParams["axes.unicode_minus"] = False
            break

from matplotlib import font_manager
CN_FONTS = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "Source Han Sans SC", "WenQuanYi Zen Hei", "Arial Unicode MS"]

def setup_cn_fonts():
    available = {f.name for f in font_manager.fontManager.ttflist}
    for name in CN_FONTS:
        if name in available:
            plt.rcParams["font.sans-serif"] = [name]
            plt.rcParams["font.family"] = "sans-serif"
            plt.rcParams["axes.unicode_minus"] = False
            break

CITY_CN = {"Beijing": "北京", "Shanghai": "上海", "Shenzhen": "深圳", "Guangzhou": "广州", "Chengdu": "成都"}
SEASON_CN = {"Spring": "春季", "Summer": "夏季", "Autumn": "秋季", "Winter": "冬季"}
WEATHER_CN = {"Haze": "雾霾", "Cloudy": "多云", "Clear": "晴", "Fog": "雾", "Rain": "雨", "Snow": "雪"}

def ensure_dirs():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

def load_dataset(path):
    df = pd.read_csv(path)
    return df

def rename_columns(df):
    mapping = {
        "PM2.5 (µg/m³)": "pm25",
        "PM10 (µg/m³)": "pm10",
        "NO2 (µg/m³)": "no2",
        "SO2 (µg/m³)": "so2",
        "CO (mg/m³)": "co",
        "O3 (µg/m³)": "o3",
        "Temperature (°C)": "temp_c",
        "Humidity (%)": "humidity_pct",
        "Wind Speed (m/s)": "wind_speed_ms",
        "Wind Direction (°)": "wind_dir_deg",
        "Pressure (hPa)": "pressure_hpa",
        "Precipitation (mm)": "precip_mm",
        "Visibility (km)": "visibility_km",
        "AQI": "aqi",
        "Season": "season",
        "City": "city",
        "Latitude": "latitude",
        "Longitude": "longitude",
        "Day of Week": "day_of_week",
        "Hour": "hour",
        "Month": "month",
        "Year": "year",
        "Weather Condition": "weather",
        "Station ID": "station_id",
    }
    df = df.rename(columns=mapping)
    return df

def coerce_types(df):
    cat_cols = ["season", "city", "weather", "day_of_week", "station_id"]
    for c in cat_cols:
        if c in df.columns:
            df[c] = df[c].astype("category")
    int_cols = ["hour", "month", "year"]
    for c in int_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").astype("Int64")
    num_cols = [c for c in df.columns if c not in cat_cols]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df

def sanitize_ranges(df):
    if "humidity_pct" in df.columns:
        df["humidity_pct"] = df["humidity_pct"].clip(lower=0, upper=100)
    for c in ["precip_mm", "wind_speed_ms", "visibility_km"]:
        if c in df.columns:
            df[c] = df[c].clip(lower=0)
    return df

def fill_missing(df):
    cat_cols = df.select_dtypes(include=["category", "object"]).columns.tolist()
    num_cols = df.select_dtypes(include=["number"]).columns.tolist()
    for c in num_cols:
        df[c] = df[c].fillna(df[c].median())
    for c in cat_cols:
        mode = df[c].mode(dropna=True)
        df[c] = df[c].fillna(mode.iloc[0] if len(mode) else "unknown")
    return df

def drop_duplicates(df):
    return df.drop_duplicates()

def iqr_winsorize(df, cols, k=1.5):
    for c in cols:
        if c in df.columns:
            q1 = df[c].quantile(0.25)
            q3 = df[c].quantile(0.75)
            iqr = q3 - q1
            lb = q1 - k * iqr
            ub = q3 + k * iqr
            df[c] = df[c].clip(lower=lb, upper=ub)
    return df

def derive_features(df):
    if "pm25" in df.columns and "pm10" in df.columns:
        ratio = df["pm25"] / df["pm10"]
        df["pm25_pm10_ratio"] = ratio.replace([np.inf, -np.inf], np.nan).fillna(0)
    return df

def clean_pipeline(df):
    df = rename_columns(df)
    df = coerce_types(df)
    df = sanitize_ranges(df)
    df = fill_missing(df)
    df = drop_duplicates(df)
    df = iqr_winsorize(df, ["pm25", "pm10", "no2", "so2", "co", "o3", "aqi"])
    df = derive_features(df)
    return df

def analyze(df):
    results = {}
    grp_city_season = df.groupby(["city", "season"]).agg(
        aqi_mean=("aqi", "mean"),
        pm25_mean=("pm25", "mean"),
        pm10_mean=("pm10", "mean"),
        no2_mean=("no2", "mean"),
        so2_mean=("so2", "mean"),
        o3_mean=("o3", "mean"),
        co_mean=("co", "mean"),
    ).reset_index()
    results["city_season_stats"] = grp_city_season

    pivot_aqi = grp_city_season.pivot(index="city", columns="season", values="aqi_mean")
    results["pivot_city_season_aqi"] = pivot_aqi

    weather_impact = df.groupby("weather")["aqi"].mean().sort_values(ascending=False)
    results["weather_impact"] = weather_impact

    hourly_aqi = df.groupby("hour")["aqi"].mean().sort_index()
    results["hourly_aqi"] = hourly_aqi

    dow_aqi = df.groupby("day_of_week")["aqi"].mean().sort_values(ascending=False)
    results["dow_aqi"] = dow_aqi

    corr_cols = ["aqi", "pm25", "pm10", "no2", "so2", "co", "o3", "temp_c", "humidity_pct", "wind_speed_ms", "pressure_hpa", "precip_mm", "visibility_km"]
    corr = df[corr_cols].corr()
    results["corr"] = corr

    top_weather = weather_impact.head(5)
    top_corr = corr["aqi"].drop("aqi").sort_values(ascending=False).head(3)
    worst_seasons = grp_city_season.sort_values("aqi_mean", ascending=False).groupby("city").head(1)

    summary_lines = []
    summary_lines.append("关键洞察：")
    summary_lines.append(f"1) AQI相关性前3特征：{', '.join([f'{i}:{round(v,3)}' for i,v in top_corr.items()])}")
    items = [f"{r['city']}-{r['season']}: {round(r['aqi_mean'],1)}" for _, r in worst_seasons.iterrows()]
    summary_lines.append(f"2) 不同城市中AQI最高的季节：{', '.join(items)}")
    summary_lines.append(f"3) AQI最高的天气条件TOP5：{', '.join([f'{idx}: {round(val,1)}' for idx,val in top_weather.items()])}")
    with open(SUMMARY_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(summary_lines))
    return results

def save_fig(fig, name):
    p = FIG_DIR / f"{name}.png"
    fig.savefig(p, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return p

def viz_box_aqi_by_season(df):
    fig, ax = plt.subplots(figsize=(8,5))
    df_plot = df.copy()
    if "season" in df_plot.columns:
        df_plot["season_cn"] = df_plot["season"].astype(str).map(SEASON_CN).fillna(df_plot["season"].astype(str))
    if "city" in df_plot.columns:
        df_plot["city_cn"] = df_plot["city"].astype(str).map(CITY_CN).fillna(df_plot["city"].astype(str))
    sns.boxplot(data=df_plot, x="season_cn", y="aqi", hue="city_cn", ax=ax)
    ax.set_title("不同城市在各季节的AQI分布")
    ax.set_xlabel("季节")
    ax.set_ylabel("空气质量指数（AQI）")
    ax.legend(title="城市", bbox_to_anchor=(1.02, 1), loc="upper left")
    return save_fig(fig, "box_aqi_by_season_city")

def viz_line_hourly_aqi(df):
    fig, ax = plt.subplots(figsize=(8,5))
    sns.lineplot(data=df.groupby("hour")["aqi"].mean().reset_index(), x="hour", y="aqi", ax=ax, marker="o")
    ax.set_title("小时平均AQI")
    ax.set_xlabel("小时")
    ax.set_ylabel("空气质量指数（AQI）")
    return save_fig(fig, "line_avg_aqi_by_hour")

def viz_heatmap_corr(corr):
    fig, ax = plt.subplots(figsize=(9,7))
    sns.heatmap(corr, cmap="RdBu_r", center=0, annot=False, ax=ax)
    ax.set_title("相关性热力图")
    return save_fig(fig, "heatmap_correlation")

def viz_scatter_pm25_aqi(df):
    cities = df["city"].cat.categories.tolist() if hasattr(df["city"], "cat") else df["city"].unique().tolist()
    keep = [c for c in ["Beijing", "Shanghai", "Shenzhen", "Guangzhou", "Chengdu"] if c in cities]
    df_plot = df[df["city"].isin(keep)].sample(frac=0.5, random_state=42) if len(df) > 20000 else df[df["city"].isin(keep)]
    fig, ax = plt.subplots(figsize=(8,5))
    if "city" in df_plot.columns:
        df_plot["city_cn"] = df_plot["city"].astype(str).map(CITY_CN).fillna(df_plot["city"].astype(str))
    sns.scatterplot(data=df_plot, x="pm25", y="aqi", hue="city_cn", ax=ax, alpha=0.7)
    sns.regplot(data=df, x="pm25", y="aqi", scatter=False, ax=ax, color="black", ci=None)
    ax.set_title("PM2.5与AQI关系")
    ax.set_xlabel("PM2.5（微克/立方米）")
    ax.set_ylabel("空气质量指数（AQI）")
    ax.legend(title="城市", bbox_to_anchor=(1.02, 1), loc="upper left")
    return save_fig(fig, "scatter_pm25_vs_aqi")

def viz_bar_weather_impact(weather_impact):
    fig, ax = plt.subplots(figsize=(9,5))
    topn = weather_impact.head(10).sort_values()
    labels_cn = [WEATHER_CN.get(str(w), str(w)) for w in topn.index]
    ax.barh(labels_cn, topn.values)
    ax.set_title("不同天气条件下的AQI（前十）")
    ax.set_xlabel("平均AQI")
    ax.set_ylabel("天气")
    return save_fig(fig, "bar_aqi_by_weather_top10")

def generate_report(results_paths):
    lines = []
    lines.append("# 数据分析与可视化期末项目报告草稿")
    lines.append("")
    lines.append("## 1. 项目概述")
    lines.append("### 1.1 数据集说明")
    lines.append("包含污染物、气象条件、AQI、城市、季节与时间字段，覆盖2015-2024 年。")
    lines.append("### 1.2 技术路线")
    lines.append("数据加载 → 清洗 → 分析 → 可视化 → 结论。")
    lines.append("")
    lines.append("## 2. 数据预处理与清洗")
    lines.append("缺失值填充（数值中位数/类别众数）、去重、范围修正、IQR法稳健截尾、类型转换与列重命名。")
    lines.append("")
    lines.append("## 3. 数据分析与洞察")
    lines.append("城市-季节多维聚合；天气条件影响；小时粒度AQI；相关性分析。详见关键洞察摘要。")
    lines.append("")
    lines.append("## 4. 数据可视化呈现")
    for title, path in results_paths.items():
        lines.append(f"### {title}")
        lines.append(f"![{title}]({path})")
        lines.append("")
    lines.append("## 5. 结论与建议")
    lines.append("PM2.5、NO2 与 AQI关联度较高；部分城市在特定季节AQI更高；不利天气条件下AQI显著升高。建议加强高发季和不利气象条件下的污染源管控。")
    lines.append("")
    lines.append("## 6. 问题与反思")
    lines.append("记录报错与解决过程；对异常值处理与模型选择的影响进行反思。")
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

def main():
    ensure_dirs()
    setup_cn_fonts()
    df = load_dataset(INPUT_CSV_PATH)
    df_clean = clean_pipeline(df)
    df_clean.to_csv(OUTPUT_DIR / "cleaned_air_pollution_china.csv", index=False)
    results = analyze(df_clean)
    p1 = viz_box_aqi_by_season(df_clean)
    p2 = viz_line_hourly_aqi(df_clean)
    p3 = viz_heatmap_corr(results["corr"])
    p4 = viz_scatter_pm25_aqi(df_clean)
    p5 = viz_bar_weather_impact(results["weather_impact"])
    generate_report({
        "箱线图：城市-季节AQI分布": p1.as_posix(),
        "折线图：小时平均AQI": p2.as_posix(),
        "热力图：相关性矩阵": p3.as_posix(),
        "散点图：PM2.5与AQI关系": p4.as_posix(),
        "柱状图：天气条件AQI（Top10）": p5.as_posix(),
    })

if __name__ == "__main__":
    main()