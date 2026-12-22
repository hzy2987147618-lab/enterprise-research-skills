"""Render a verified JSON chart specification to editable SVG and print PNG."""
import argparse
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import fontManager
from matplotlib.patches import FancyBboxPatch, Polygon

ink = "#162335"
colors = ["#2872B6", "#148579", "#B96927", "#65549D", "#487B95", "#A34567"]
fonts = ["Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", "Source Han Sans SC", "SimHei"]
font = next((f for f in fonts if f in {x.name for x in fontManager.ttflist}), None)
if not font:
    raise SystemExit("请安装 Noto Sans CJK SC 等中文字体后重试")
plt.rcParams.update({"font.family": font, "font.size": 14, "text.color": ink,
                     "svg.fonttype": "none", "axes.unicode_minus": False,
                     "text.parse_math": False})

def diagram(ax, kind, rows):
    n = len(rows)
    if not 2 <= n <= 5 or any(len(r) != 2 or not all(isinstance(x, str) and x.strip() for x in r) for r in rows):
        raise ValueError("需要 2–5 组名称与说明")
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    if kind == "tree":
        ax.plot([.5,.5], [1,.82], color="#96ACBF")
        ax.plot([.5/n,1-.5/n], [.82,.82], color="#96ACBF")
    for i,(label, detail) in enumerate(rows):
        c = colors[i]
        if kind == "layers":
            y = .85 - i*.72/(n-1)
            ax.add_patch(Polygon([(.03,y),(.33,y),(.43,y+.105),(.13,y+.105)],
                                 facecolor=c+"35", edgecolor=c))
            ax.add_patch(Polygon([(.03,y),(.33,y),(.43,y+.105),(.43,y+.07),(.33,y-.035),(.03,y-.035)],color=c))
            ax.plot([.31,.48],[y+.05,y+.05],color=c)
            ax.text(.5,y+.05,label+"  ·  "+detail,va="center")
        else:
            x = (i+.5)/n
            if kind == "tree":
                ax.annotate("",(x,.66),(x,.83),arrowprops=dict(arrowstyle="-|>",color="#96ACBF"))
            elif i:
                ax.annotate("",(i/n+.016,.39),(i/n-.016,.39),arrowprops=dict(arrowstyle="-|>",color=ink))
            ax.add_patch(FancyBboxPatch((i/n+.018,.11),1/n-.036,.54,
                         boxstyle="round,pad=0.004,rounding_size=0.018",fc=c+"15",ec="none"))
            ax.text(x,.49,label,ha="center",va="center",color=c,weight="bold",size=16)
            ax.text(x,.28,detail,ha="center",va="center")

def render(data, out):
    kind, rows = data["type"], data["rows"]
    if not isinstance(rows, list) or any(not isinstance(row, list) or len(row) != 2
                                         or not isinstance(row[0], str) or not row[0].strip()
                                         for row in rows):
        raise ValueError("每行须为标签与值，标签不能为空")
    if kind == "donut" and data.get("same_basis", True) is not True:
        raise ValueError("分母未核实或统计口径不一致，请保留表格")
    fig,ax = plt.subplots(figsize=(10,4.6))
    fig.subplots_adjust(left=.12,right=.95,bottom=.17,top=.81)
    fig.suptitle(data["title"],size=19,weight="bold",y=.96)
    if kind in ("tree","flow","layers"):
        ax.set_position([.02,.07,.96,.74])
        diagram(ax,kind,rows)
    else:
        labels, values = zip(*rows)
        if len(set(labels)) != len(labels) or len(labels)<2:
            raise ValueError("至少两个不同标签")
        if any(type(v) not in (int,float) or not math.isfinite(v) for v in values if v is not None):
            raise ValueError("数值无效")
        if kind == "donut":
            if len(rows)>6 or any(v is None or v<=0 for v in values) or not math.isclose(sum(values),100,abs_tol=.01):
                raise ValueError("占比应为正数，合计 100%，最多六类")
            wedges,_ = ax.pie(values,colors=colors,startangle=90,wedgeprops=dict(width=.32,edgecolor="white"))
            ax.legend(wedges,[f"{k}   {v:g}%" for k,v in rows],loc="center left",bbox_to_anchor=(1,.5),frameon=False)
            ax.set_position([.08,.02,.52,.82])
        else:
            ax.spines[:].set_visible(False)
            ax.grid(axis="y",alpha=.2)
            ax.set_axisbelow(True)
            ax.set_ylabel(data["unit"], rotation=0, labelpad=16)
            if kind=="bar" and None not in values:
                ax.bar_label(ax.bar(labels,values,width=.55,color=colors[0]),padding=4)
            elif kind=="line" and sum(v is not None for v in values)>=2:
                ax.plot(labels,values,"o-",lw=2.6,color=colors[1])
                for k,v in rows:
                    if v is not None:
                        ax.annotate(f"{v:g}", (k,v), xytext=(0,8),textcoords="offset points",ha="center")
            else:
                raise ValueError("检查类型或缺失值")
            ax.margins(y=.18)
            if kind == "bar" and not any(values):
                ax.set_ylim(0,1)
    fig.canvas.draw()
    for ext in ("svg","png"):
        fig.savefig(out.with_suffix("."+ext),dpi=300,facecolor="white")
    plt.close(fig)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("output", type=Path)
    args=parser.parse_args()
    if any(args.output.with_suffix("."+e).exists() for e in ("svg","png")):
        parser.error("请换用未占用的输出名称")
    render(json.loads(args.spec.read_text(encoding="utf-8-sig")),args.output)
