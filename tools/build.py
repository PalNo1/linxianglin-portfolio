"""生成 index.html。改文案改这里，然后运行：python3 tools/build.py"""
import html, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = json.load(open(os.path.join(ROOT, "tools", "media.json")))
UPDATED = "2026-11-30"
PHONE = "19988206378"
e = html.escape

# 视频清单：编号、标题、数据、单位、说明。编号对应网盘原文件名前缀。
EXCERPT = set()
VIDEOS = {
    "A1": ("率土之滨 × 网易春风", "156w", "播放", "游戏 IP × 品牌联动短片"),
    "A2": ("娇兰佳人 × 东风启辰", "12w", "播放", "美妆 × 汽车异业合作"),
    "A3": ("肯德基 × 埃及展", "44w", "销售", "展馆联动 · 门票引流"),
    "A4": ("国家图书馆 × 小西天特展", "27w", "销售", "文博特展宣发"),
    "A5": ("南越王博物院 × 埃及展", "42w", "销售", "文博特展宣发"),
    "A6": ("网易春风 · 品牌口播", "148w", "播放", "品牌官号口播"),
    "A7": ("IP 口播 · 虚拟主持", "90w", "播放", "IP 官号口播栏目"),
    "A8": ("IP 口播 · 剧情解说", "11w", "播放", "IP 官号口播栏目"),
    "A9": ("官号热梗 ·「已老实」", "73w", "播放", "品牌官号追热点"),
    "B1": ("铠甲勇士 AI 短片 · 乐队", "366w", "播放", "AI 生成 · IP 官号"),
    "B2": ("铠甲勇士 AI 短片 · 机车变身", "112w", "播放", "AI 生成 · IP 官号"),
    "B3": ("铠甲勇士 AI 热梗 · 月下", "427w", "播放", "32.6w 点赞 · 1.7w 评论"),
    "B4": ("红米手机 × 铠甲勇士 AI 商单", "613w", "播放", "21.2w 点赞 · 品牌定制"),
    "B5": ("铠甲勇士 AI 短剧", "526w", "播放", "AI 生成 · 剧情短剧"),
    "B6": ("AI 漫剧 · 付费内容", "APP", "付费", "AI 漫剧 · App 付费上架"),
    "B7": ("AI 漫剧 · 星际篇", "12w", "播放", "AI 漫剧 · 科幻题材"),
    "C1": ("外贸积木 · 货架视频", "245w", "销售", "积木玩具 · 商品展示"),
    "C2": ("外贸积木 · 货架视频", "584w", "销售", "积木玩具 · 商品展示"),
    "C3": ("外贸积木 · 货架视频", "114w", "销售", "积木玩具 · 商品展示"),
    "C4": ("网易春风 · 货架视频", "47w", "销售", "成人用品品牌 · 商品展示"),
    "C5": ("KONO 洗护 · 信息流", "¥129w", "销售", "国货洗护 · 信息流投放"),
    "C6": ("网易春风 · 信息流", "¥12w", "销售", "成人用品品牌 · 信息流投放"),
    "C7": ("网易春风 · 信息流", "¥4w", "销售", "成人用品品牌 · 二次元向"),
    "C8": ("网易春风 · 信息流", "¥2w", "销售", "成人用品品牌 · 二次元向"),
    "D1": ("抖音 UGC · 聊天记录体", "2000w", "播放", "自孵化素人号"),
    "D2": ("抖音热梗 · 铠甲 cos", "811w", "播放", "自孵化达人号"),
    "D3": ("抖音 cos · 群像", "682w", "播放", "自孵化达人号"),
    "D4": ("抖音 cos · 变装", "24w", "播放", "自孵化达人号"),
    "D5": ("抖音 UGC · 职场", "391w", "播放", "自孵化素人号"),
    "D6": ("抖音营销号 · 资讯", "62w", "播放", "营销号矩阵"),
    "D7": ("游戏剪辑", "57w", "播放", "游戏向达人号"),
    "D8": ("AI 仿真开箱博主", "5w", "播放", "AI 数字人 · 开箱测评"),
    "D9": ("美业剧情 · 门店", "4w", "销售", "同城团购引流"),
    "D10": ("美业剧情 · 反转", "6w", "播放", "同城团购引流"),
    "D11": ("美业 TVC", "7w", "播放", "门店品宣片"),
}


def ar(code):
    m = MEDIA[code]
    return f"{m['w']}/{m['h']}"


def dur(code):
    s = MEDIA[code]["dur"]
    return f"{s // 60}:{s % 60:02d}"


def video_src(code):
    c = code.lower()
    hi = "media/{0}.mp4?v=3".format(c)
    if min(MEDIA[code]["w"], MEDIA[code]["h"]) > 720:
        return hi, "media/720/{0}.mp4?v=1".format(c)
    return hi, ""


def vcard(code, group):
    t, num, unit, note = VIDEOS[code]
    c = code.lower()
    hi, low = video_src(code)
    low_attr = ' data-low="{0}"'.format(low) if low else ""
    land = " land" if MEDIA[code]["w"] > MEDIA[code]["h"] else ""
    short = {"C1": " short crop-top", "C5": " short crop-bottom"}.get(code, "")
    ex = " · 节选" if code in EXCERPT else ""
    return f'''<div class="vcard{land}{short}" data-lb="{group}" data-video="{hi}"{low_attr} data-cap="{e(t)} · {e(num)} {e(unit)}{ex}">
  <div class="thumb"><img loading="lazy" decoding="async" src="img/v/{c}.jpg?v=6" alt="{e(t)}"><span class="dur">{dur(code)}{ex}</span><i class="pi"></i><b class="badge">{e(num)}<small>{e(unit)}</small></b></div>
  <h4>{e(t)}</h4><p>{e(note)}</p>
</div>'''


def vgrid(codes, group, cls=""):
    name = ("vgrid " + cls).strip()
    return f'<div class="{name}">\n' + "\n".join(vcard(c, group) for c in codes) + "\n</div>"


def case_video(code, label="播放成片", eager=False):
    c = code.lower()
    t = VIDEOS[code][0]
    hi, low = video_src(code)
    low_attr = ' data-low="{0}"'.format(low) if low else ""
    load = "" if eager else ' loading="lazy"'
    return f'''<div class="video" style="--ar:{ar(code)}" data-video="{hi}"{low_attr}>
          <button class="play" aria-label="播放{e(t)}"><img{load} decoding="async" src="img/v/{c}.jpg?v=6" alt=""><span>{label}</span></button>
        </div>'''


def strip(items, group, cls="", aspect=None):
    lis = []
    for src, cap, *extra in items:
        li_cls = f' class="{extra[0]}"' if extra else ""
        st = f' style="--ar:{aspect}"' if aspect else ""
        lis.append(f'<li{li_cls} data-lb="{group}" data-cap="{e(cap)}"><div class="ph"{st}><img loading="lazy" src="img/{src}.jpg" alt="{e(cap)}"></div><span>{e(cap)}</span></li>')
    return f'<ol class="strip {cls}">\n' + "\n".join(lis) + "\n</ol>"


def case(num, code, typ, title, small, meta, paras, extra="", facts=None):
    m = "\n".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in meta)
    p = "\n".join(f"<p>{x}</p>" for x in paras)
    f = ""
    if facts:
        f = '<ul class="facts">' + "".join(f"<li><b>{e(a)}</b>{e(b)}</li>" for a, b in facts) + "</ul>"
    wide = " wide" if MEDIA[code]["w"] > MEDIA[code]["h"] else ""
    return f'''
  <article class="case" data-num="{num}">
    <div class="wrap">
      <div class="case-body{wide}">
        {case_video(code, eager=(num == "01"))}
        <div class="case-copy">
          <p class="case-type">{e(typ)}</p>
          <h3>{e(title)}<small>{e(small)}</small></h3>
          <dl class="meta">{m}</dl>
          <div class="case-text">{p}{f}</div>
        </div>
      </div>
      {extra}
    </div>
  </article>'''


aigc_cases = "".join([
    case("01", "B4", "AIGC · 品牌定制商单 · 抖音 @铠甲勇士", "红米手机 × 铠甲勇士", "AI 商单 · 613w 播放 · 21.2w 点赞",
         [("我负责", "创意、脚本、AI 分镜与镜头生成、剪辑包装"), ("类型", "IP 联名定制广告"), ("工具", "Seedance · 剪映")],
         ["把铠甲勇士的变身桥段和红米新机的卖点揉在一起：暗场里手机背面亮起铠甲图腾，绿光点亮机身，雨夜中铠甲战士现身，最后落版回到产品。产品特写和 IP 战斗场景都用 AI 生成。",
          "做 AI 产品广告最怕产品在镜头里变形。我先把手机外观、背部图腾和品牌字标做成固定参考，再按分镜逐镜生成、挑片和局部修补，保证 30 秒里产品始终是同一台手机。",
          "上线后在铠甲勇士官号拿到 613w 播放、21.2w 点赞。"],
         facts=[("613w", "播放"), ("21.2w", "点赞"), ("32s", "片长")]),
    case("02", "B3", "AIGC · IP 热梗 · 抖音 @铠甲勇士", "月下 · iPhone Duo", "AI 热梗短片 · 427w 播放",
         [("我负责", "选题、分镜、AI 生成、剪辑"), ("片长", "10 秒 · 横屏"), ("工具", "Seedance · Flux · 剪映")],
         ["10 秒的小片：一台折叠屏手机在星空里缓缓展开，屏幕里是满月和铠甲战士的剪影，战士一步踏出屏幕，最后定格在巨大的满月前。画面做成电影感横屏，粉丝截图就能当壁纸。",
          "时长短、记忆点集中，上线后拿到 427w 播放、32.6w 点赞、1.7w 评论。"],
         facts=[("427w", "播放"), ("32.6w", "点赞"), ("1.7w", "评论")]),
    case("03", "B1", "AIGC · IP 短片 · 抖音 @铠甲勇士", "铠甲勇士 AI 短片 · 乐队", "AI 短片 · 366w 播放",
         [("我负责", "选题、脚本、分镜、生成与剪辑"), ("类型", "IP 官号短片"), ("工具", "Seedance · Midjourney · 剪映")],
         ["铠甲勇士官号上的一支 AI 短片。从选题、脚本、分镜到生成和剪辑独立完成，上线后拿到 366w 播放。",
          "真人和铠甲同框时很容易变形。我先用三视图把人物和铠甲的外观固定下来，再按统一的提示词规范逐镜生成，保证整支片子里人物和场景保持一致。"],
         facts=[("366w", "播放"), ("33s", "片长")]),
    case("04", "B6", "AIGC · AI 漫剧 · App 付费内容", "AI 漫剧 · 付费篇", "漫剧单集 · 上架 App 付费内容",
         [("我负责", "剧本改编、角色设定、分镜、AI 出图与动态化、剪辑配音"), ("类型", "AI 漫剧 / 动态漫"), ("工具", "Seedance · Midjourney · Flux · 剪映")],
         ["面向 App 付费栏目的 AI 漫剧：白发女主的人设、服装和五官要贯穿整集不跑偏，对话框和字幕按漫剧阅读节奏排版。",
          "这是我从「做 IP 短视频」走向「做 AI 漫剧导演」的作品，也是目前最想继续深入的方向：剧本拆镜、角色资产锁定、批量镜头把关和成片节奏都能独立跑通。"]),
])

# 首页轮播只放已经在页面上的竖屏成片，顺序从代表作到账号。
PORTRAIT = ["B4", "B5", "B1", "B2", "B6", "B7", "A4", "A9", "A6", "A2",
            "D1", "D3", "D5", "C5", "C1", "D4", "D6", "D9", "D10", "D11"]


FAN_TAG = {"A": "BRAND FILM", "B": "AI FILM", "C": "FEED AD", "D": "ACCOUNT"}


def fan_card(i, code):
    t, num, unit, note = VIDEOS[code]
    c = code.lower()
    hi, low = video_src(code)
    low_attr = ' data-low="{0}"'.format(low) if low else ""
    return '''<button class="fan-card" type="button" data-video="{hi}"{low} data-cap="{cap}" data-cursor="PLAY" aria-label="{title}">
      <span class="fan-card-inner">
        <img class="fan-canvas" src="img/v/{c}.jpg?v=6" alt="" draggable="false">
        <span class="fan-card-top"><span>{idx} / {total}</span><span>{tag}</span></span>
        <span class="fan-card-copy"><span>{stat}</span><b>{title}</b><i>{note}</i></span>
      </span>
    </button>'''.format(
        hi=hi, low=low_attr, cap=e(t + " · " + num + " " + unit), title=e(t), c=c,
        idx="{:02d}".format(i + 1), total="{:02d}".format(len(PORTRAIT)),
        tag=FAN_TAG.get(code[0], "FILM"), stat=e(num + " " + unit), note=e(note))


reel_cards = "\n".join(fan_card(i, code) for i, code in enumerate(PORTRAIT))
REEL_TAGS = ["AI DIRECTOR", "AI SHORTS", "MOTION COMICS", "BRAND FILMS", "IP ACCOUNTS", "FEED ADS"]
reel_tags = "".join("<span>{0}</span><i>✳</i>".format(t) for t in REEL_TAGS) * 3

hero_slides = [
    ("ai-3", "《月下》 · 铠甲勇士 AI 热梗 · 427w 播放"),
    ("ai-2", "红米手机 × 铠甲勇士 · AI 商单 · 613w 播放"),
    ("ai-1", "铠甲勇士 AI 短剧 · 封面"),
]
hs_imgs = "\n".join(
    '<img class="hs-img{active}" src="img/{src}.jpg" alt="{alt}"{extra}>'.format(
        active=" active" if i == 0 else "", src=s, alt=e(c),
        extra=' fetchpriority="high"' if i == 0 else ' loading="lazy"')
    for i, (s, c) in enumerate(hero_slides))
hs_dots = "\n".join(
    '<button{cls} type="button" aria-label="第 {n} 张"></button>'.format(
        cls=' class="active"' if i == 0 else "", n=i + 1)
    for i in range(len(hero_slides)))

accounts = [
    ("acc-kjys-ks", "快手 · 铠甲勇士", "715.7W+", "粉丝", "奥飞头部 IP 官号，快手号 1862346670"),
    ("acc-xyk-bili", "B站 · 星夜铠", "4.5W", "粉丝", "奥飞新特摄 IP，内容制作 + 粉丝群运营"),
    ("acc-tryfun-dy", "抖音 · tryfun 旗舰店", "37.8W", "粉丝", "网易春风，从账号定位到日常更新全程负责"),
    ("acc-kono", "抖音 · KONO 精选", "274.7W", "粉丝", "国货洗护品牌，信息流广告制作与投放"),
    ("acc-gialen", "微博 · 娇兰佳人", "74.6W", "粉丝", "连锁美妆品牌，内容运营 + 品牌商务"),
    ("acc-aip", "抖音 · AIP 美肤旗舰店", "0→5000", "粉", "冷启动起号，售出同城团券 2000+"),
]
acc_html = '''<div class="acc big" data-lb="acc" data-cap="抖音 · 铠甲勇士 · 900W+ 粉丝"><div class="ph"><img loading="lazy" src="img/acc-kjys-dy.jpg" alt="抖音铠甲勇士"></div><div><h4>抖音 · 铠甲勇士</h4><p class="num">900W+<small>粉丝</small></p><p>奥飞头部特摄 IP 官方账号，抖音号 kaijia2020。负责选题、内容制作与账号矩阵统筹，刑天 15 周年系列单条最高播放 8800W+。</p></div></div>\n'''
acc_html += "\n".join(
    f'<div class="acc" data-lb="acc" data-cap="{e(n)} · {e(num)} {e(u)}"><div class="ph"><img loading="lazy" src="img/{s}.jpg" alt="{e(n)}"></div><h4>{e(n)}</h4><p class="num">{e(num)}<small>{e(u)}</small></p><p>{e(d)}</p></div>'
    for s, n, num, u, d in accounts)

brands = ("中国国家图书馆 小西天 南越王博物院 肯德基 京东 羊城晚报 周六福 海尔 CoCo都可 广汽集团 上好佳 太二酸菜鱼 六桂福珠宝 卡萨帝 罗马仕 "
          "曼迪 金龙鱼 北京越野 东风启辰 好想你 格兰仕 健力宝 虎哥回收 九牧 娇兰佳人 新日电动车 万家乐 阳江十八子 一只酸奶牛 真维斯 红米 赛尔号 王牌竞速 明日之后 永劫无间").split()

PAGE = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>林向林 · AI 影像导演 / 新媒体内容作品集</title>
<meta name="description" content="林向林的作品集：AI 短片、AI 短剧与漫剧、品牌商单、IP 账号矩阵运营。5 年头部 IP 与品牌内容经验，单条最高播放 8800W+。">
<meta property="og:title" content="林向林 · AI 影像导演 / 新媒体内容作品集">
<meta property="og:description" content="AI 短片 · AI 漫剧 · 品牌商单 · IP 账号矩阵。单条最高播放 8800W+，全网粉丝覆盖 1600W+。">
<meta property="og:image" content="img/ai-3.jpg">
<meta name="theme-color" content="#F8F5F1">
<link rel="stylesheet" href="assets/site.css?v=22">
</head>
<body>

<header class="nav" id="top">
  <div class="nav-in">
    <a class="logo" href="#top">林向林<i>Lin Xianglin</i></a>
    <nav aria-label="页面导航">
      <a href="#aigc">AIGC 作品</a>
      <a href="#videos">视频作品</a>
      <a href="#accounts">账号运营</a>
      <a href="#brands">品牌合作</a>
      <a href="#experience">工作履历</a>
      <a href="#services">合作方向</a>
    </nav>
    <button class="lang" type="button" id="lang" aria-label="Switch to English">EN</button>
    <a class="btn btn-sm" href="#contact">联系合作</a>
  </div>
</header>

<main>

<section class="hero wrap">
  <div class="hero-text">
    <p class="kicker">AI Director · Content Creator</p>
    <h1><span class="name">Lin</span><span class="tag">AI 影像导演 · 新媒体内容主理人</span></h1>
    <p class="lede">5 年头部 IP 与品牌内容经验，也独立制作漫剧和 MV。<br>从拆剧本、画分镜、锁角色和场景资产，到生成镜头、剪辑配乐都能自己跑通。</p>
    <div class="hero-cta">
      <a class="btn" href="#aigc">看作品</a>
      <a class="btn btn-ghost" href="#contact">联系合作</a>
    </div>
    <dl class="stats">
      <div><dt>8800W+</dt><dd>单条最高播放</dd></div>
      <div><dt>1600W+</dt><dd>全网粉丝覆盖</dd></div>
      <div><dt>4500W+</dt><dd>AI 内容累计曝光</dd></div>
      <div><dt>200+</dt><dd>品牌合作项目</dd></div>
    </dl>
  </div>
  <figure class="hero-media hero-slider" aria-label="代表作轮播">
    <div class="hero-stage">
      {hs_imgs}
      <button class="hs-btn hs-prev" type="button" aria-label="上一张">‹</button>
      <button class="hs-btn hs-next" type="button" aria-label="下一张">›</button>
    </div>
    <div class="hero-foot">
      <figcaption class="hs-cap">{e(hero_slides[0][1])}</figcaption>
      <div class="hs-dots">{hs_dots}</div>
    </div>
  </figure>
</section>

<section class="featured" id="portrait" aria-labelledby="portrait-title">
  <div class="featured-heading">
    <div class="featured-kicker">
      <span><i></i>SELECTED FILMS / 竖屏成片</span>
      <span>SCROLL / DISCOVER</span>
    </div>
    <h2 id="portrait-title">VIDEO<br><span>WORKS</span></h2>
    <p>角色、品牌与故事，收进同一支镜头。<br>短片、商单、漫剧，都为一眼记住而做。</p>
  </div>
  <div class="showcase-stage is-orbit">
    <div class="stage-grid" aria-hidden="true"></div>
    <div class="fan-deck">{reel_cards}</div>
  </div>
  <div class="featured-footer">
    <span>20 FILMS</span>
    <span>HOVER · DRAG · PLAY</span>
    <a href="#aigc">看全部作品 <i>↓</i></a>
  </div>
</section>
<div class="ticker" aria-hidden="true"><div class="ticker-track">{reel_tags}{reel_tags}</div></div>
<div class="cursor" aria-hidden="true"><span>PLAY</span></div>

<!-- AIGC 代表作 -->
<div class="dark-band" id="aigc">
  <section class="section">
    <div class="wrap"><div class="sec-head">
      <p class="kicker">AIGC Works</p>
      <h2>AI 短片 · 短剧 · 漫剧</h2>
      <p class="sec-sub">在奥飞和网易期间用 AI 做的 IP 内容与品牌商单，AI 广告和剧情片累计曝光 4500W+，<br>带来直接广告收益 40W+。以下作品从选题、脚本、分镜到生成与剪辑均由我独立完成。</p>
    </div>
    </div>
    {aigc_cases}
    <div class="wrap">
      <div class="group-head"><h3>更多 AIGC 作品</h3><p>点击卡片播放</p></div>
      {vgrid(["B5", "B2", "B7"], "aigc-more", "inline")}
    </div>
  </section>
</div>

<div class="dark-band" id="workflow">
<section class="section wrap">
  <div class="sec-head">
    <p class="kicker">Process &amp; Tools</p>
    <h2>制作流程与工具</h2>
    <p class="sec-sub">一条 AIGC 内容从选题到复盘的六步流程，也是目前团队在跑的标准作业方式。</p>
  </div>
  <ol class="steps six">
    <li><b>选题拆解</b><span>明确视频目标与内容方向，先定注意力钩子。</span></li>
    <li><b>脚本文案</b><span>选题 → 脚本 → 文案定稿，卡点前置到文字阶段。</span></li>
    <li><b>分镜设计</b><span>AI 辅助镜头拆分与画面参考，锁定风格与时长。</span></li>
    <li><b>视频生成</b><span>AI 生图 + AI 生视频，一致性方案保证角色不飘。</span></li>
    <li><b>剪辑包装</b><span>剪辑、字幕、音效与成片，多平台适配输出。</span></li>
    <li><b>投放复盘</b><span>控评、数据回流与下一轮选题，形成闭环。</span></li>
  </ol>
  <p class="fine">常规档期：单条短视频 3–5 个工作日；AI 短片 7–10 个工作日；系列化项目按周迭代。</p>
  <div class="toolrows">
    <div><span>AI 生成分镜画面</span><ul class="chips"><li>Seedance</li><li>Flux</li><li>Midjourney</li><li>Claude</li></ul></div>
    <div><span>AI 生图 / 设计</span><ul class="chips"><li>DALL·E 3</li><li>Stable Diffusion</li><li>可灵</li><li>通义万相</li></ul></div>
    <div><span>选题 / 方案提效</span><ul class="chips"><li>WorkBuddy</li><li>千问办公</li><li>Cursor</li><li>GPT</li><li>DeepSeek</li><li>Codex</li></ul></div>
    <div><span>剪辑 / 视觉</span><ul class="chips"><li>剪映</li><li>Premiere</li><li>Photoshop</li><li>可画</li><li>稿定设计</li><li>Nuendo</li></ul></div>
    <div><span>投放 / 数据</span><ul class="chips"><li>巨量引擎</li><li>巨量千川</li><li>巨量星图</li><li>巨量算数</li><li>蝉妈妈</li><li>飞瓜</li></ul></div>
  </div>
</section>
</div>

<!-- 视频作品 -->
<section id="videos" class="section wrap">
  <div class="sec-head">
    <p class="kicker">Selected Videos</p>
    <h2>独立制作视频作品</h2>
    <p class="sec-sub">品牌联动、带货信息流和自孵化达人号三类内容，数据为上线后自然流或投放实绩。<br>所有视频点开即可在线播放</p>
  </div>
  <div class="group-head"><h3>品牌联动 · IP 官号</h3><p>游戏 / 汽车 / 快消 / 文博跨界合作与官号栏目</p></div>
  {vgrid(["A1", "A3", "A7", "A8", "A4", "A2", "A6", "A9"], "brand-v", "works")}
  <div class="group-head"><h3>带货 · 信息流</h3><p>货架内容与信息流广告，信息流投放累计销售 ¥1000W+</p></div>
  {vgrid(["C2", "C3", "C7", "C8", "C4", "C1", "C5"], "sale-v", "works")}
  <div class="group-head"><h3>达人 · 素人号矩阵</h3><p>自孵化的素人号、cos 号、营销号与美业号</p></div>
  {vgrid(["D2", "D7", "D1", "D3", "D5", "D6", "D4", "D9", "D10", "D11"], "kol-v", "works")}
</section>

<!-- 账号运营 -->
<div class="dark-band" id="accounts">
<section class="section wrap">
  <div class="sec-head">
    <p class="kicker">Account Operation</p>
    <h2>头部 IP + 品牌账号矩阵</h2>
    <p class="sec-sub">运营头部 IP「铠甲勇士」与「星夜铠」「醒狮侠」官方账号，以及网易春风、娇兰佳人、KONO 等品牌账号，累计孵化 18 个成品账号。</p>
  </div>
  <div class="accounts">
{acc_html}
  </div>
  <div class="big-stats">
    <div><b>1600W+</b><span>全网粉丝覆盖</span></div>
    <div><b>2 个</b><span>百万级头部账号</span></div>
    <div><b>4 大</b><span>主流平台官方阵地</span></div>
    <div><b>5000W+</b><span>社媒年曝光（自然流）</span></div>
  </div>

  <div class="group-head" style="margin-top:80px"><h3>分平台数据表现</h3><p>自然流数据截图节选</p></div>
  {strip([("data-xt-dy", "抖音 · 刑天 15 周年系列"), ("data-xt-bili", "B站 · 刑天 15 周年系列，1534.3W 播放"), ("data-hot", "抖音 · 铠甲勇士登上热榜 TOP13")], "data", "three", "3/4")}
  <div style="height:16px"></div>
  {strip([("data-pcg", "抖音 PCG · 官号内容"), ("data-ugc", "抖音 UGC · 自孵化素人号"), ("data-sph", "视频号 · 自然流"), ("data-wb", "微博 · 自然流")], "data", "pair", "16/9")}
  <ul class="facts">
    <li><b>8800W+</b>单条最高播放</li><li><b>359.5W</b>单条最高点赞</li><li><b>6W+</b>单条最高评论</li><li><b>1534.3W</b>B站系列内容播放</li>
  </ul>
</section>
</div>

<!-- 品牌合作 -->
<section id="brands" class="section wrap">
  <div class="brands">
    <div class="logo-wall" data-lb="brand" data-cap="部分合作品牌"><img loading="lazy" src="img/brand-wall.jpg" alt="合作品牌墙"></div>
    <div>
      <div class="sec-head">
        <p class="kicker">Brand Partnership</p>
        <h2>200+ 品牌商业化合作</h2>
        <p class="sec-sub">覆盖快消、3C、汽车、美妆、文旅、食品、家居等行业。合作形式包括品牌定制内容、IP 联名授权联动、线上线下整合传播。</p>
      </div>
      <div class="brand-list">{"".join(f"<span>{e(b)}</span>" for b in brands)}</div>
      <p class="brand-note">以上为部分合作品牌；奥飞/网易/娇兰任职期间联动品牌方180+，积累了多品类品牌资源。</p>
    </div>
  </div>
  <div class="group-head" style="margin-top:64px"><h3>案例一览</h3><p>点击查看大图</p></div>
  {strip([("brand-seer", "赛尔号 × 铠甲勇士 · 17 周年联动"), ("brand-wpjs", "王牌竞速 × 铠甲勇士 · 联动"), ("brand-mrzh", "明日之后 × 铠甲勇士 · 联动"), ("brand-yjwj", "永劫无间 × 铠甲勇士 · 联动")], "brand", "", "16/9")}
  <div style="height:16px"></div>
  {strip([("brand-kfc", "肯德基 × 埃及展 · 展馆联动"), ("brand-nyw", "南越王 × 埃及展"), ("brand-nlc", "国家图书馆 × 小西天展"), ("brand-gialen-zlf", "娇兰佳人 × 周六福 · 新年联名"), ("brand-dianping", "大众点评 × 娇兰佳人 · 神评活动")], "brand", "five", "3/4")}
</section>

<!-- 经历 -->
<div class="dark-band" id="experience">
<section class="section wrap">
  <div class="sec-head">
    <p class="kicker">Experience</p>
    <h2>工作履历</h2>
  </div>
  <ol class="timeline">
    <li>
      <div><p class="when">2026.04 — 2026.11</p><p class="co">奥飞娱乐</p><p class="role">内容主管</p></div>
      <ul>
        <li><b>内容运营：</b>操盘铠甲勇士等 IP 矩阵，条均点赞 20w+，单条最高 8000w。</li>
        <li><b>AIGC：</b>搭建脚本到成片的工作流，曝光 4500w+，广告收益 40w+。</li>
        <li><b>团队管理：</b>统筹 3 个特摄 IP 的选题与制作，订立 SOP 与 AIGC 流程。</li>
        <li><b>商业变现：</b>授权 5 家、商单 ¥220w+，带动玩具 GMV ¥490w+。</li>
      </ul>
    </li>
    <li>
      <div><p class="when">2024.07 — 2026.02</p><p class="co">网易严选</p><p class="role">内容运营</p></div>
      <ul>
        <li><b>账号运营：</b>独立负责多平台矩阵，年曝光 5000w+，孵化 15 个账号、增粉 30w+。</li>
        <li><b>AIGC：</b>用 AI 把制作成本降低 65%，20 个月 AI 视频曝光 1400w。</li>
        <li><b>整合营销：</b>统筹信息流广告，付费流量年营收 ¥1000w。</li>
      </ul>
    </li>
    <li>
      <div><p class="when">2022.10 — 2024.07</p><p class="co">娇兰佳人</p><p class="role">内容运营</p></div>
      <ul>
        <li><b>品牌运营：</b>负责全平台与官网内容，年曝光 2800w+，矩阵增粉 15w+。</li>
        <li><b>电商销售：</b>年 GMV ¥80w，同城团券 7000+，统筹 6 个事业部的内容中台。</li>
        <li><b>整合营销：</b>联动品牌方 120+，覆盖销售、公关与异业合作。</li>
      </ul>
    </li>
  </ol>
  <p class="edu">中国海洋大学（985）· 法学学士 · 2018 — 2022　｜　B站 6 级号，抖音 / 小红书 / TikTok / X / YouTube 均有账号，自媒体获赞 50w+</p>
</section>
</div>

<!-- 合作方向 -->
<section id="services" class="section wrap">
  <div class="sec-head">
    <p class="kicker">Open for Collaboration</p>
    <h2>擅长与合作方向</h2>
    <p class="sec-sub">目前在看远程 AI 导演、漫剧 / 品牌短片、MV 与视觉设计相关的合作机会。</p>
  </div>
  <div class="services">
    <div class="svc hl"><h4>AI 漫剧 / 短剧导演</h4><p>剧本拆镜、角色与场景资产锁定、批量镜头把关和成片节奏，有团队统筹与 SOP 搭建经验，可远程协作。</p><p class="deliv">输出：分镜表 · 角色资产 · 分集成片</p></div>
    <div class="svc"><h4>品牌短片 / AI 商单</h4><p>把产品卖点和 IP、热点结合，先锁死产品外观再生成镜头，兼顾商业质感与平台流量逻辑。</p><p class="deliv">输出：15–60 秒成片 · 横竖多版本</p></div>
    <div class="svc"><h4>MV 与音乐视觉</h4><p>按节拍与段落设计视觉叙事，AI 生成画面 + 剪辑卡点，适合歌曲宣发与音乐短视频切片。</p><p class="deliv">输出：完整 MV · 封面视觉 · 短视频切片</p></div>
    <div class="svc"><h4>视觉设计 / KV</h4><p>AI 出图结合 PS 精修，做 IP 海报、活动主视觉、联名物料与社媒封面。</p><p class="deliv">输出：主视觉 · 海报 · 社媒物料</p></div>
    <div class="svc"><h4>IP 社媒内容与矩阵</h4><p>从 0 起号到百万粉官号都做过，熟悉抖音 / B站 / 小红书 / 视频号自然流爆款逻辑。</p><p class="deliv">输出：账号定位 · 选题体系 · 内容 SOP</p></div>
    <div class="svc"><h4>信息流与内容变现</h4><p>信息流投放销售 ¥1000w+、社媒内容引流变现 ¥1300w+，能让内容和生意做结合。</p><p class="deliv">输出：信息流素材 · 货架视频 · 投放复盘</p></div>
  </div>
</section>

<!-- 联系 -->
<section id="contact" class="section contact wrap">
  <p class="kicker">Get in touch</p>
  <h2>聊聊下一支片子，<br>或者下一个账号。</h2>
  <div class="contact-pills">
    <a class="btn" href="tel:{PHONE}">电话 / 微信：{PHONE}</a>
    <span class="btn btn-ghost">广州 · 支持远程协作</span>
    <a class="btn btn-ghost" href="https://pan.baidu.com/s/1NEf6uInW4izyBh-TYztUZg?pwd=1122" target="_blank" rel="noopener">作品原片 · 百度网盘</a>
    <a class="btn btn-ghost" href="files/lin-xianglin-portfolio.pdf" download="林向林-新媒体作品集.pdf">下载作品集 PDF</a>
    <a class="btn btn-ghost" href="files/lin-xianglin-resume.pdf" download="林向林-简历.pdf">下载简历 PDF</a>
  </div>
</section>

</main>

<footer class="foot">
  <div class="wrap">
    <p>© 2026 林向林 · 更新于 {UPDATED}。作品仅供展示，未经授权请勿转载或二次使用。</p>
    <a href="#top">回到顶部</a>
  </div>
</footer>

<div class="lb" id="lb" hidden>
  <button class="lb-x" id="lb-x" aria-label="关闭">×</button>
  <button class="lb-nav lb-prev" id="lb-prev" aria-label="上一个">‹</button>
  <div class="lb-stage" id="lb-stage"></div>
  <button class="lb-nav lb-next" id="lb-next" aria-label="下一个">›</button>
  <p class="lb-cap" id="lb-cap"></p>
</div>

<script src="assets/i18n.js?v=16"></script>
<script src="assets/app.js?v=10"></script>
</body>
</html>
'''

open(os.path.join(ROOT, "index.html"), "w").write(PAGE)
print("index.html", len(PAGE))
