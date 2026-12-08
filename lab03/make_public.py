# 单元 14：导出三份公开 CSV（脱敏）
# 规则：发件人、邮箱、主题按出现顺序编号换代号（三份表共用同一套编号）；
#       正文替换为“已脱敏 + 原字符数”；邮件ID 与时间保留，便于三张表按 ID 对齐。
from pathlib import Path
import pandas as pd

PRIVATE = Path.cwd() / "private_data"
PUBLIC = Path.cwd() / "data"
PUBLIC.mkdir(exist_ok=True)

FILES = ["mail_basic.csv", "mail_pages.csv", "mail_details.csv"]
frames = {}
for name in FILES:
    p = PRIVATE / name
    if p.exists():
        frames[name] = pd.read_csv(p, dtype=str, keep_default_na=False)
    else:
        print("跳过（未找到）：", p.name)

# 先扫一遍三份表，建立统一编号，保证同一发件人/邮箱/主题在任何表里代号一致。
s_map, e_map, t_map = {}, {}, {}
for df in frames.values():
    for col, mp in (("发件人", s_map), ("邮箱", e_map), ("主题", t_map)):
        if col in df.columns:
            for v in df[col]:
                if v and v not in mp:
                    mp[v] = len(mp) + 1


def to_public(df):
    out = df.copy()
    if "发件人" in out.columns:
        out["发件人"] = out["发件人"].map(lambda v: f"发件人{s_map[v]:02d}" if v else "")
    if "邮箱" in out.columns:
        out["邮箱"] = out["邮箱"].map(lambda v: f"sender{e_map[v]:02d}@example.com" if v else "")
    if "主题" in out.columns:
        out["主题"] = out["主题"].map(lambda v: f"主题{t_map[v]:02d}" if v else "")
    if "正文" in out.columns:
        out["正文"] = out["正文"].map(lambda v: f"【正文已脱敏，原 {len(v)} 字】" if v else "")
    if "附件文件" in out.columns:
        out["附件文件"] = ""          # 附件未选做，公开表留空
    return out


for name, df in frames.items():
    target = PUBLIC / name.replace(".csv", "_public.csv")
    to_public(df).to_csv(target, index=False, encoding="utf-8-sig")
    print(f"{target.name}：{len(df)} 行")

print("公开 CSV 已生成：", PUBLIC)
