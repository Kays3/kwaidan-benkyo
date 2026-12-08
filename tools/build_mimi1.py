#!/usr/bin/env python3
"""Build days/2026-12-09.json (Kwaidan day 1: 耳無芳一の話, paragraphs 0-10) from the Aozora XHTML.

Usage: python3 -I build_mimi1.py <aozora-xhtml-utf8> <out.json>
The passage text comes only from the fetched file; this script adds study ruby, TTS text and lesson data.
"""
import html, json, re, sys

SRC, OUT = sys.argv[1], sys.argv[2]
PARAS = range(0, 11)

s = open(SRC, encoding="utf-8").read()
main = re.search(r'<div class="main_text">(.*?)<div class="bibliographical_information">', s, re.S).group(1)
title = html.unescape(re.sub(r"<[^>]+>", "", re.search(r'<h1 class="title">(.*?)</h1>', s, re.S).group(1))).strip()

# Aozora ruby -> X（Y） (kept as explicit (base, reading) tokens so base boundaries stay exact)
RUBY = ""
main = re.sub(r"<ruby><rb>(.*?)</rb><rp>.*?</rp><rt>(.*?)</rt><rp>.*?</rp></ruby>",
              lambda m: RUBY + m.group(1) + "（" + m.group(2) + "）" + RUBY, main)
# gaiji images: 廴＋囘 is a variant of 廻
GAIJI = {"「廴＋囘」": ("廻", "めぐ")}
def gaiji(m):
    alt = m.group(1)
    for k, (ch, rd) in GAIJI.items():
        if k in alt:
            return RUBY + ch + "（" + rd + "）" + RUBY
    return "〓[" + alt + "]"
main = re.sub(r'<img[^>]*alt="([^"]*)"[^>]*>', gaiji, main)
main = re.sub(r"<br\s*/?>", "\n", main)
main = html.unescape(re.sub(r"<[^>]+>", "", main)).replace("\r", "")
paras = [p.strip().lstrip("　") for p in main.split("\n") if p.strip()]

def tokens(p):
    out = []
    for i, part in enumerate(p.split(RUBY)):
        if not part:
            continue
        if i % 2:
            b, r = re.match(r"(.*)（(.*)）$", part).groups()
            out.append((b, r))
        else:
            out.append((part, None))
    return out

# study-aid readings: applied to the first occurrence in each paragraph, longest key first
EXTRA = {
    "壇ノ浦": "だんのうら", "平族": "へいぞく", "源族": "げんぞく", "安徳天皇": "あんとくてんのう",
    "滅亡": "めつぼう", "怨霊": "おんりょう", "祟": "たた", "個処": "かしょ", "平家蟹": "へいけがに",
    "幾千": "いくせん", "幽霊火": "ゆうれいび", "漁夫": "ぎょふ", "鬼火": "おにび", "叫喚": "きょうかん",
    "顕": "あらわ", "漕": "こ", "赤間ヶ関": "あかまがせき", "阿彌陀寺": "あみだじ", "建立": "こんりゅう",
    "入水": "じゅすい", "歴歴": "れきれき", "石碑": "せきひ", "法会": "ほうえ", "禍": "わざわ",
    "完き": "まったき", "証拠": "しょうこ", "芳一": "ほういち", "盲人": "もうじん", "吟誦": "ぎんしょう",
    "琵琶法師": "びわほうし", "琵琶": "びわ", "奏する": "そうする", "奏して": "そうして", "妙": "みょう", "弾奏": "だんそう",
    "凌駕": "りょうが", "重もに": "おもに", "鬼神": "きじん", "深切": "しんせつ", "住職": "じゅうしょく",
    "招じて": "しょうじて", "技倆": "ぎりょう", "受納": "じゅのう", "檀家": "だんか", "納所": "なっしょ",
    "縁側": "えんがわ", "帰来": "きらい", "夜半": "やはん", "跫音": "あしおと", "底力": "そこぢから",
    "無作法": "ぶさほう", "威嚇": "いかく", "縮": "ちぢ", "盲目": "もうもく", "御座います": "ございます",
    "解りません": "わかりません", "拙者": "せっしゃ", "近処": "きんじょ", "滞在": "たいざい",
    "所望": "しょもう", "即刻": "そっこく", "宜い": "よい", "反く": "そむく", "草履": "ぞうり",
    "巧者": "こうしゃ", "甲冑": "かっちゅう", "著けて": "つけて", "定めし": "さだめし", "衛士": "えじ",
    "大名": "だいみょう", "外ならぬ": "ほかならぬ", "覚った": "さとった", "大門": "だいもん",
    "外にしては": "ほかにしては", "開門": "かいもん", "閂": "かんぬき", "這入": "はい", "襖": "ふすま",
    "雨戸": "あまど", "召使": "めしつかい", "見当": "けんとう", "板鋪": "いたじき", "宮中": "きゅうちゅう",
    "何故": "なぜ", "恐わがる": "こわがる", "方方": "かたがた", "下ノ関": "しものせき", "焦慮": None,
}
# ruby only over the kanji part when the key ends in okurigana
def split_okuri(k, r):
    m = re.match(r"^(.*?[一-鿿々ヶノ])([぀-ゟ]*)$", k)
    base, ok = m.groups()
    if ok and r.endswith(ok):
        return base, r[: len(r) - len(ok)], ok
    return k, r, ""

KEYS = sorted([k for k, v in EXTRA.items() if v], key=len, reverse=True)

def add_ruby(toks):
    used = set()
    out = []
    for text, rd in toks:
        if rd is not None:
            out.append((text, rd))
            continue
        segs = [(text, None, False)]
        for k in KEYS:
            if k in used:
                continue
            new = []
            done = False
            for t, r, fixed in segs:
                if fixed or done or k not in t:
                    new.append((t, r, fixed))
                    continue
                i = t.index(k)
                base, reading, ok = split_okuri(k, EXTRA[k])
                if t[:i]:
                    new.append((t[:i], None, False))
                new.append((base, reading, True))
                rest = ok + t[i + len(k):]
                if rest:
                    new.append((rest, None, False))
                done = True
            if done:
                used.add(k)
            segs = new
        out.extend((t, r) for t, r, _ in segs)
    return out

def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def to_h(toks):
    return "".join(esc(t) if r is None else "<ruby>" + esc(t) + "<rt>" + esc(r) + "</rt></ruby>" for t, r in toks)

SAY_FIX = [("云", "い"), ("何故", "なぜ"), ("御座", "ござ"), ("這入", "はい"), ("方方", "かたがた"),
           ("得なかった", "えなかった"), ("何んだか", "なんだか"), ("拭（ふ）き", "ふき")]
def to_say(toks):
    out = []
    for t, r in toks:
        if r is None:
            for a, b in SAY_FIX:
                t = t.replace(a, b)
            out.append(t)
        else:
            out.append(r)
    return "".join(out)

def split_sentences(toks):
    """split a token list after 。！？ (with following closing quotes), never inside ruby"""
    sents, cur = [], []
    for t, r in toks:
        if r is not None:
            cur.append((t, r))
            continue
        buf = ""
        i = 0
        while i < len(t):
            buf += t[i]
            if t[i] in "。！？":
                j = i + 1
                while j < len(t) and t[j] in "』」）":
                    buf += t[j]
                    j += 1
                nxt = t[j] if j < len(t) else ""
                closing = j > i + 1
                keep = (nxt == "—") or (nxt in ("と", "、") and (closing or t[i] in "！？")) or (nxt == "　" and t[i] in "！？")
                if not keep:
                    cur.append((buf, None))
                    sents.append(cur)
                    cur, buf = [], ""
                i = j
                continue
            i += 1
        if buf:
            cur.append((buf, None))
    if cur:
        sents.append(cur)
    # glue sentences that are only closing quotes/spaces
    return [s for s in sents if "".join(t for t, _ in s).strip("　 ")]

EN = [
    "More than seven hundred years ago, at Dan-no-ura in the Straits of Shimonoseki, the last battle of the long struggle between the Heike (the Taira clan) and the Genji (the Minamoto clan) was fought. There at Dan-no-ura the Heike perished utterly, together with their women and children and their infant emperor, remembered today as the Emperor Antoku. For seven hundred years since, that sea and shore have been haunted by their angry spirits... Elsewhere I have told my readers about the strange crabs found there, called Heike crabs, whose backs bear human faces and which are said to be the souls of Heike warriors. But many strange things are seen and heard all along that coast. On dark nights thousands of ghostly fires drift along the water's edge or flicker over the waves: pale lights that fishermen call oni-bi, 'demon fires'. And when the wind rises, great cries like the clamour of battle come in from the sea.",
    "In former times the Heike were far more restless than they are now. They would rise up beside boats rowing past at night and try to sink them, and they lay in wait for swimmers to drag them under. It was to appease these dead that Amidaji, the Buddhist temple of Akamagaseki, was built, and its cemetery was laid out beside it on the shore. In the cemetery stood several stone monuments carved with the names of the drowned emperor and his great retainers, and Buddhist services for their souls were held there in proper order. After the temple was built and the tombs were made, the Heike did less harm than before. Even so, they kept doing strange things now and then, a sign that they had not found perfect peace.",
    "Some hundreds of years ago there lived at Akamagaseki a blind man named Hōichi, famous for his skill at recitation and at playing the biwa. He had been trained to recite and play from childhood, and while still a boy he had surpassed his teachers. As a professional biwa-hōshi he became known above all for reciting the histories of the Heike and the Genji, and it was said that when he sang the song of the battle of Dan-no-ura, even demons could not hold back their tears.",
    "When Hōichi was starting out he was very poor, but he had a kind friend to help him. This was the priest of Amidaji, a lover of poetry and music, who often invited Hōichi to the temple to play and recite. Later the priest, deeply impressed by the young man's remarkable skill, proposed that Hōichi make the temple his home, and Hōichi gratefully accepted. He was given a room in the temple, and in return for his food and lodging he was asked only to entertain the priest with the biwa on evenings when he had nothing else to do.",
    "One summer night the priest was called to perform a Buddhist service at the house of a parishioner who had died, and he went out with his acolyte, leaving Hōichi alone in the temple. It was a hot night, and the blind man went out to cool himself on the veranda in front of his sleeping room. The veranda overlooked a small garden at the back of Amidaji. Hōichi waited for the priest to come back, easing his loneliness by practising on his biwa. Midnight passed and the priest did not return. But the air was still too hot to be comfortable indoors, so Hōichi stayed outside. Presently he heard footsteps approaching from the back gate. Someone crossed the garden, came up to the veranda and stopped right in front of him, but it was not the priest. A deep voice called the blind man's name, abruptly and rudely, the way a samurai summons an inferior:",
    "'Hōichi!'",
    "Hōichi was too startled to answer for a moment, and the voice called again in the tone of a stern command:",
    "'Hōichi!'",
    "'Yes!' answered the blind man, shrinking at the threat in the voice. 'I am blind! I cannot tell who is calling!'",
    "The stranger softened his tone. 'There is nothing to be afraid of. I live near this temple, and I have been sent to you with a message. My present lord is a person of very high rank, staying here at Akamagaseki with many fine attendants. He wished to see the battlefield of Dan-no-ura, and today he went to view it. He has heard that you are skilled at reciting the story of that battle and wishes to hear you perform. So take your biwa and come with me at once to the house where the noble company is waiting.'",
    "In those days the order of a samurai could not lightly be refused. So Hōichi put on his sandals, took his biwa and went out with the stranger. The man guided him skilfully, yet Hōichi had to walk very fast, and the hand that led him was like iron. The clank of the warrior's steps soon showed that he was in full armour, perhaps some palace guard on duty. Hōichi's first alarm passed, and he began to think himself lucky: he remembered the retainer's words, 'a person of very high rank', and decided that the lord who wanted to hear him recite could be nothing less than a daimyō of the first rank. Presently the samurai stopped, and Hōichi understood that they had come to a large gateway. This puzzled him, for he did not think there was any large gate in that part of town apart from the main gate of Amidaji. 'Kaimon!' (open the gate) the samurai called; there was the sound of a bar being drawn, and the two went in. They crossed a wide garden and stopped again before an entrance. There the warrior called out loudly, 'Ho, within! I have brought Hōichi.' Then came hurrying footsteps, the sliding of fusuma and storm shutters, and women's voices. From the women's speech Hōichi knew they were servants of a noble house, but he could not guess what kind of place he had been brought to. Nor was there time to think about it. He was led up several stone steps, told on the last of them to take off his sandals, and then, guided by a woman's hand, he went along an endless stretch of polished plank floor, round more pillar corners than he could remember, and across astonishingly wide matted floors, to the middle of a great room. Hōichi felt that many people were gathered there. The rustle of silk was like the sound of leaves in a forest. He could also hear many voices murmuring in low tones, and the speech was the speech of the court.",
]

out_paras = [{"s": [{"h": esc(title), "say": "みみなしほういちのはなし"}], "en": "The Story of Mimi-nashi-Hōichi"}]
plain = ""
for n, i in enumerate(PARAS):
    assert "〓" not in paras[i], "unhandled gaiji in paragraph %d" % i
    toks = add_ruby(tokens(paras[i]))
    plain += "".join(t for t, _ in tokens(paras[i]))
    sents = split_sentences(toks)
    out_paras.append({"s": [{"h": to_h(st), "say": to_say(st)} for st in sents], "en": EN[n]})

nxt_plain = "".join(t for t, _ in tokens(paras[PARAS[-1] + 1]))
first = "".join(t for t, _ in tokens(paras[0])).split("、")
day = {
    "date": "2026-12-09",
    "day": 1,
    "work": "小泉八雲『怪談』戸川明三訳",
    "part": "耳無芳一の話（一）",
    "title": "".join(t for t, _ in tokens(paras[0]))[:28] + "…",
    "source": "https://www.aozora.gr.jp/cards/000258/files/42927_15424.html",
    "chars": len(plain),
    "next": "耳無芳一の話（二）「" + nxt_plain[:26] + "…」",
    "paras": out_paras,
    "notes": [
        "云う＝言う、深切＝親切、技倆＝技量、近処＝近所、個処＝箇所、板鋪＝板敷。青空文庫は1937年の家庭版を新字新仮名に直している。",
        "跫音（あしおと）＝足音。著（つ）ける＝着ける。這入（はい）る＝入る。宜（よ）い＝良い。恐（こ）わがる＝怖がる。重（お）もに＝主に。",
        "焦慮（もが）く・整然（ちゃん）と・首途（かどで）は、漢字の意味に和語の読みをあてた原本のルビ。",
        "歴歴・下下・方方は踊り字「々」を漢字の繰り返しで書いたもの。今は歴々・下々・方々。下下のルビは原本どおり「したじた」。",
        "「柱の角を廻（めぐ）り」の「廻」は底本では「廴＋囘」の異体字（青空文庫では外字画像）。ここでは通常の「廻」で示した。",
        "平族・源族はハーンの英語 Taira clan / Minamoto clan の直訳。普通は平氏・源氏と言う。赤間ヶ関は下関の古名、阿彌陀寺（阿弥陀寺）は今の赤間神宮。",
        "「呼ばわる」＝大声で呼ぶ。「〜して居る」「〜して置く」などは新字新仮名化のとき仮名に開かれている（底本注記）。",
    ],
    "vocab": [
        ["怨霊", "おんりょう", "vengeful ghost, spirit bearing a grudge", "怨霊（今も同じ）"],
        ["祟る", "たたる", "to haunt, bring a curse upon", "祟る／たたられる"],
        ["凌駕する", "りょうがする", "to surpass, outdo", "上回る"],
        ["招じる", "しょうじる", "to invite in (formal)", "招き入れる"],
        ["檀家", "だんか", "family belonging to a temple, parishioner", "檀家（今も同じ）"],
        ["跫音", "あしおと", "sound of footsteps", "足音"],
        ["無作法", "ぶさほう", "rude, ill-mannered", "失礼／不作法"],
        ["威嚇", "いかく", "threat, intimidation", "脅し"],
        ["即刻", "そっこく", "at once, immediately", "すぐに"],
        ["巧者", "こうしゃ", "skilful, adroit", "上手"],
        ["見当が付かない", "けんとうがつかない", "to have no idea, be unable to guess", "見当がつかない"],
        ["証拠", "しょうこ", "proof, evidence", "証拠（今も同じ）"],
    ],
    "grammar": [
        {"t": "〜に外ならない（〜にほかならない）", "f": "名詞＋に外ならない／外ならぬ",
         "n": "本文「第一流の大名に外ならぬと考えた」— 'is nothing other than, can only be'. 書き言葉で断定を強める。現代は「ほかならない」と仮名で書くのが普通。",
         "ex": ["この成功は、皆さんの協力の結果にほかならない。", "This success is nothing other than the result of everyone's cooperation."]},
        {"t": "〜得る／〜得ない（〜うる・える／〜えない）", "f": "動詞ます形＋得る／得ない",
         "n": "本文「鬼神すらも涙をとどめ得なかった」— 'can / cannot'. 可能を表す書き言葉。肯定は「うる」「える」の両方、否定は「えない」だけ。「あり得ない」は会話でもよく使う。",
         "ex": ["そんな事故は、どこでも起こり得る。", "An accident like that could happen anywhere."]},
    ],
    "n1": "N1 では「〜に外ならない」「〜得ない」のほか、「〜すら」（鬼神すらも）や「定めし〜であろう」（＝きっと〜だろう）のような書き言葉の強調・推量がよく出る。",
    "quiz": [
        {"q": "平家の人達が以前ほど禍いをしなくなったのは、何の後か。",
         "o": ["阿彌陀寺と墓地ができてから", "芳一が琵琶を弾き始めてから", "漁夫が鬼火を見なくなってから", "安徳天皇が亡くなってから"],
         "x": "「この寺が建立され、その墓が出来てから以後、平家の人達は以前よりも禍いをする事が少くなった」。"},
        {"q": "寺に住まわせてもらう代わりに、芳一が頼まれたことは何か。",
         "o": ["用のない晩に琵琶を奏して住職を悦ばすこと", "毎朝寺の庭を掃除すること", "法会で経を読むこと", "檀家の家を回って吟誦すること"],
         "x": "「食事と宿泊とに対する返礼として、別に用のない晩には、琵琶を奏して、住職を悦ばすという事だけが注文されていた」。"},
        {"q": "芳一は、迎えに来た侍が甲冑を著けていることを何で知ったか。",
         "o": ["足どりのカタカタいう音", "侍が自分でそう言った", "門番がそう教えた", "手引きの手が温かかった"],
         "x": "「武者の足どりのカタカタいう音はやがて、その人がすっかり甲冑を著けている事を示した」。手は「鉄のよう」だった。"},
        {"q": "復習：「悟る」の読みはどれか。",
         "o": ["さとる", "さわる", "ごる", "しる"],
         "x": "悟る（さとる）= to realise. 今日の「覚（さと）った」も同じ意味。"},
        {"q": "復習：「〜や否や」を正しく使った文はどれか。",
         "o": ["ベルが鳴るや否や、生徒たちは教室を飛び出した。", "明日は雨や否や、出かけない。", "彼は学生や否や、よく勉強する。", "食べたや否や、寝てしまいたい。"],
         "x": "動詞辞書形＋や否や = 'the moment, as soon as'."},
        {"q": "復習：「バスがなければ、歩いて行くまでだ」の意味に近いのはどれか。",
         "o": ["歩いて行けばいいだけだ", "歩いて行くつもりはない", "歩いて行くはずがない", "歩いて行ったことがある"],
         "x": "辞書形＋までだ = '(if there is no other way) I will simply …'."},
    ],
    "voices": [],
}
json.dump(day, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("paras", len(out_paras), "sentences", sum(len(p["s"]) for p in out_paras), "chars", day["chars"])
print("title:", day["title"]); print("next:", day["next"])
