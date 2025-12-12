# 1. 导入依赖库
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# 2. 全局设置（解决中文乱码+图表风格）
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']  # 支持中文和英文
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
sns.set_style('whitegrid')  # 图表风格
plt.figure(figsize=(12, 8))  # 默认图表大小

# 3. 数据加载与初步探索（先确认字段名，避免猜想与字段不匹配）
# 读取CSV文件（若路径不同，需修改为你的文件路径）
df = pd.read_csv('student-scores.csv')

# 3.1 查看数据基本信息（重点确认是否包含猜想所需字段）
print("="*50)
print("1. 数据基本信息（确认字段是否匹配猜想）")
print("="*50)
print(f"数据形状（行×列）：{df.shape}")
print("\n字段名列表：")
print(df.columns.tolist())  # 打印所有字段名，方便后续核对
print("\n前5行数据：")
print(df.head())
print("\n数据类型与缺失值：")
print(df.info())

# 3.2 数据预处理（处理缺失值/异常值，避免影响验证结果）
print("\n" + "="*50)
print("2. 数据预处理（缺失值+异常值处理）")
print("="*50)
# 处理缺失值：数值型字段用中位数填充，分类字段用众数填充
for col in df.columns:
    if df[col].dtype in ['int64', 'float64']:
        df[col].fillna(df[col].median(), inplace=True)
    else:
        df[col].fillna(df[col].mode()[0], inplace=True)

# 处理异常值（以成绩字段为例，假设成绩范围0-100，超出视为异常）
# 自动识别所有以 "_score" 结尾的成绩字段，作为成绩列集合
score_cols = [col for col in df.columns if col.endswith('_score') or col.lower().endswith('score')]
for col in score_cols:
    # 有些列可能不是数值类型，先尝试转换，再裁剪到合理范围
    df[col] = pd.to_numeric(df[col], errors='coerce')
    df[col] = df[col].fillna(df[col].median())
    df[col] = np.clip(df[col], 0, 100)

# 计算衍生字段（使用检测到的成绩列，避免硬编码列名）
if len(score_cols) > 0:
    df['avg_score'] = df[score_cols].mean(axis=1)
    df['total_score'] = df[score_cols].sum(axis=1)
else:
    df['avg_score'] = np.nan
    df['total_score'] = np.nan
print(f"\n预处理后数据缺失值情况：\n{df.isnull().sum()}")
print(f"预处理后成绩字段统计：\n{df[score_cols].describe()}")

# 4. 逐一验证5个猜想（含统计分析+可视化）
print("\n" + "="*50)
print("3. 猜想验证（共5个）——将分别生成 5 张图片并保存到当前目录")
print("="*50)

# 尝试自动匹配学习时长字段（常见命名变体）
study_col = next((c for c in ['study_hours', 'weekly_self_study_hours', 'weekly_study_hours', 'study_time'] if c in df.columns), None)
# 可能的辅导/代理列
tutor_col = next((c for c in ['tutoring', 'extracurricular_activities', 'part_time_job'] if c in df.columns), None)
# 作业完成率代理（若无作业列，则使用缺勤天数作为代理分组：缺勤天数多 → 可能作业完成率低）
hw_col = next((c for c in ['homework_completion', 'homework_rate', 'homework_completion_rate'] if c in df.columns), None)
# 睡眠时间代理（若无 sleep 列，则使用兼职情况（part_time_job）作为睡眠不足的可能代理）
sleep_col = next((c for c in ['sleep_hours', 'sleep_time', 'hours_of_sleep'] if c in df.columns), None)

# 确保中文字体在 Windows 上有回退选项
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# ---------- 猜想1：学习时长与成绩正相关（图1） ----------
if study_col is not None:
    print("\n【猜想1】使用字段：", study_col)
    corr = df[study_col].corr(df['avg_score'])
    print(f"学习时长与三科平均分的相关系数：{corr:.3f}")
    plt.figure(figsize=(8,6))
    sns.regplot(x=study_col, y='avg_score', data=df, color='tab:blue', line_kws={'color':'red'})
    plt.title(f'学习时长与三科平均分关系（相关系数：{corr:.3f}）', fontsize=14)
    plt.xlabel('每周自学时长（小时）')
    plt.ylabel('三科平均分（0-100）')
    plt.tight_layout()
    plt.savefig('1_study_hours_vs_avg.png', dpi=300)
    plt.close()
else:
    print("\n【猜想1】未检测到学习时长字段，无法直接验证。已跳过绘图。")

# ---------- 猜想2：是否参加课外辅导影响成绩（图2） ----------
if tutor_col is not None:
    print("\n【猜想2】使用代理字段：", tutor_col)
    stats = df.groupby(tutor_col)['total_score'].agg(['median','mean','count'])
    print(stats)
    plt.figure(figsize=(8,6))
    sns.boxplot(x=tutor_col, y='total_score', data=df, palette='Set2')
    plt.title('是否参加（代理）活动 与 三科总分关系')
    plt.xlabel(tutor_col)
    plt.ylabel('三科总分（0-{}）'.format(len(score_cols)*100))
    plt.tight_layout()
    plt.savefig('2_tutoring_boxplot.png', dpi=300)
    plt.close()
else:
    print("\n【猜想2】未检测到辅导字段及可用代理，已跳过绘图。")

# ---------- 猜想3：作业完成率与不及格比例（图3） ----------
if hw_col in df.columns:
    print("\n【猜想3】使用字段：", hw_col)
    df['completion_group'] = pd.cut(df[hw_col], bins=[0,70,90,100], labels=['低(<70%)','中(70-90%)','高(>=90%)'])
    fail_rate = df.groupby('completion_group')['avg_score'].apply(lambda x: (x<60).sum()/len(x)*100)
    print(fail_rate)
    plt.figure(figsize=(8,6))
    fail_rate.plot(kind='bar', color='orange')
    plt.title('不同作业完成率组的不及格比例 (%)')
    plt.xlabel('作业完成率组')
    plt.ylabel('不及格比例 (%)')
    plt.tight_layout()
    plt.savefig('3_homework_fail_rate.png', dpi=300)
    plt.close()
else:
    # 使用缺勤天数作为代理：缺勤越多可能作业完成率越差
    if 'absence_days' in df.columns:
        print("\n【猜想3】未检测到作业完成率字段，使用 'absence_days' 作为代理分组")
        df['absence_group'] = pd.cut(df['absence_days'], bins=[-1,1,4,365], labels=['低缺勤','中缺勤','高缺勤'])
        fail_rate = df.groupby('absence_group')['avg_score'].apply(lambda x: (x<60).sum()/len(x)*100)
        print(fail_rate)
        plt.figure(figsize=(8,6))
        fail_rate.plot(kind='bar', color='orange')
        plt.title("（代理）不同缺勤组的不及格比例 (%)（用作业完成率代理）")
        plt.xlabel('缺勤组')
        plt.ylabel('不及格比例 (%)')
        plt.tight_layout()
        plt.savefig('3_homework_fail_rate_proxy_absence.png', dpi=300)
        plt.close()
    else:
        print("\n【猜想3】无法检测到作业完成率或缺勤字段，已跳过绘图。")

# ---------- 猜想4：睡眠时间与成绩稳定性（图4） ----------
if sleep_col in df.columns:
    print("\n【猜想4】使用字段：", sleep_col)
    df['sleep_group'] = pd.cut(df[sleep_col], bins=[0,6,8,24], labels=['睡眠不足(<6h)','睡眠适中(6-8h)','睡眠充足(>=8h)'])
    stds = df.groupby('sleep_group')['avg_score'].std()
    print(stds)
    plt.figure(figsize=(8,6))
    stds.plot(kind='bar', color='green')
    plt.title('不同睡眠组的成绩标准差（越小越稳定）')
    plt.xlabel('睡眠组')
    plt.ylabel('平均分标准差')
    plt.tight_layout()
    plt.savefig('4_sleep_stability.png', dpi=300)
    plt.close()
else:
    # 使用兼职作为睡眠/负担代理（有兼职可能睡眠更少/学习时间受限）
    if 'part_time_job' in df.columns:
        print("\n【猜想4】未检测到睡眠字段，使用 'part_time_job' 作为睡眠充足性的代理")
        stds = df.groupby('part_time_job')['avg_score'].std()
        print(stds)
        plt.figure(figsize=(8,6))
        stds.plot(kind='bar', color='green')
        plt.title('(代理) 兼职与成绩稳定性（平均分标准差）')
        plt.xlabel('是否兼职')
        plt.ylabel('平均分标准差')
        plt.tight_layout()
        plt.savefig('4_sleep_stability_proxy_parttime.png', dpi=300)
        plt.close()
    else:
        print("\n【猜想4】无法检测到睡眠或兼职字段，已跳过绘图。")

# ---------- 猜想5：性别对不同科目成绩的差异影响（图5） ----------
if 'gender' in df.columns and len(score_cols) > 0:
    print("\n【猜想5】使用字段： gender 与 成绩列：", score_cols)
    df['gender'] = df['gender'].astype(str).str.capitalize()
    # 为尽量贴合原猜想，选择 math_score、english_score；若没有语文，用 history_score 代替
    subj_cols = []
    if 'math_score' in df.columns:
        subj_cols.append('math_score')
    if 'english_score' in df.columns:
        subj_cols.append('english_score')
    if 'chinese_score' in df.columns:
        subj_cols.append('chinese_score')
    else:
        # 用 history_score 或 geography_score 作为人文科目代理（说明将在输出中标注）
        for proxy in ['history_score','geography_score']:
            if proxy in df.columns:
                subj_cols.append(proxy)
                break
    gender_subject = df.groupby('gender')[subj_cols].mean()
    print(gender_subject)
    plt.figure(figsize=(8,6))
    gender_subject.plot(kind='bar')
    plt.title('不同性别的科目平均分对比')
    plt.xlabel('性别')
    plt.ylabel('科目平均分（0-100）')
    plt.legend(title='科目', bbox_to_anchor=(1.05,1), loc='upper left')
    plt.tight_layout()
    plt.savefig('5_gender_subjects.png', dpi=300)
    plt.close()
else:
    print("\n【猜想5】未检测到性别或成绩字段，已跳过绘图。")

print("\n" + "="*50)
print("4. 绘图完成：已保存 5 张或多张相关图片（根据可用字段生成）。")
print("图片示例文件名：1_study_hours_vs_avg.png, 2_tutoring_boxplot.png, 3_homework_fail_rate*.png, 4_sleep_stability*.png, 5_gender_subjects.png")
print("请查看当前目录下生成的图片。如需我把每张图片集成为单个报告图片或 PDF，我可以继续处理。")