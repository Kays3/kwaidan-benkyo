# Japanese reading: log, plan and banks

Rebuilt on 2026-12-09 from the published day files (2026-12-05 to 2026-12-09). The original
version of this file was not available. Words and grammar taught before 2026-12-05 (the earlier
short-story lessons) are missing from the banks below; the 2026-12-05 review questions show at
least 無論 and 枕元 were taught then. Add them back if the old log turns up.

## Goal

Read modern classics first published before 1929, aiming at JLPT N1-level reading. Short stories
first. One new day per run, published on https://kays3.github.io/kwaidan-benkyo/ (GitHub Pages from
`main`) with two recorded voices. The daily steps are in `PROMPT.md`; this file holds what the docs
can't: the plan, the next start, the banks and the log.

## Current work

芥川龍之介『藪の中』(1922), Aozora card 179 (file 179_15255.html, saved in `sources/aozora/`). Seven statements
about one death; the first four (木樵り, 旅法師, 放免, 媼) are done. It continues with 多襄丸の白状.

中谷宇吉郎『百日物語』より, ハワイの三篇 (ハワイの色, ハワイの雪, ホノルル) is finished: 2026-12-16 and 2026-12-23.

坂口安吾「真珠」 (1942, card 45872): one lesson of two extracts on the Pearl Harbor attack, 2026-12-24, finished as planned.

小泉八雲『怪談』 and 夏目漱石『夢十夜』 are paused part-way; see Paused work.

## Plan

| Work | Day | Date | Part | Approx. chars |
| --- | --- | --- | --- | --- |
| 藪の中 | 1 | 2026-12-22 | 四人の証言 | 1,998 |
| 藪の中 | 2 | next run | 多襄丸の白状 | ~3,100 |
| 藪の中 | 3 | after that | 女の懺悔・死霊の物語 | ~3,300 |
| 百日物語 | 1 | 2026-12-16 | ハワイの色・ハワイの雪 | 2,124 |
| 百日物語 | 2 | 2026-12-23 | ホノルル (finished) | 1,054 |
| 真珠 | 1 | 2026-12-24 | ハワイ奇襲の日（two extracts, finished） | 1,838 |
| 怪談 | 1 | 2026-12-09 | 耳無芳一の話（一）, Aozora paragraphs 0–10 | 2,721 |
| 怪談 | 2 | 2026-12-10 | 耳無芳一の話（二）, paragraphs 11–32 | 2,896 |
| 怪談 | 3 | paused | 耳無芳一の話（三）, paragraphs 33–51 (the sutra, the ears, the ending) | ~2,450 |

## Next start

藪の中, 多襄丸の白状: 「あの男を殺したのはわたしです。」 It runs to 「…どうか極刑に遇わせて下さい。（昂然たる態度）」,
before the heading 清水寺に来れる女の懺悔 (leave out the × separator line). Both voices need 多襄丸 spelled
タジョーマル in `say_fix`; see `lessons/2026-12-22.json` for the other fixes.

## Paused work

### 小泉八雲『怪談』

小泉八雲『怪談』, Japanese translation on Aozora Bunko (author page: person258).

- 耳無芳一の話, translated by 戸川明三 (card 42927). Aozora 底本: 小泉八雲全集第八卷 家庭版,
  第一書房, 1937. The card gives no 初出. The NDL catalogue lists the first edition of 第一書房's
  小泉八雲全集 as 1926–1928, with 第八卷 dated 1927. The catalogue record has no table of contents, so
  "怪談 is in the 1927 第八卷" is inferred from the 家庭版 volume numbering, not confirmed.
- The other 怪談 stories on Aozora are translated by 田部隆次 and have the same 1937 底本:
  おしどり (59734), お貞のはなし (59735), 雪女 (50326), ろくろ首 (50327), 青柳のはなし (59733),
  食人鬼 (59736), 十六日桜 (59737). A search of the author page for むじな, 乳母, 鏡と鐘, 安芸, 力ばか
  and 蓬莱 found nothing; 策略, 葬られたる秘密, 日まわり and 虫 were not searched.

Story order: the 2026-12-09 run did not fetch the book's table of contents. Before starting the next
story, confirm the order of 『怪談』 from a source (not from memory) and record it here. Only the eight
Aozora cards above are known to be available.

Next start: 耳無芳一の話（三）, Aozora paragraph 33: 「芳一は長い間それを語るに躊躇していた。」 It runs to the end of the
story (the sutra written on Hōichi's body, the ears, the ending). Build it with the repository pipeline:

```bash
python3 tools/fetch_aozora.py https://www.aozora.gr.jp/cards/000258/files/42927_15424.html \
        --start 芳一は長い間それを語るに躊躇していた -o sources/<date>.txt
```

Check that the passage stops at the end of 耳無芳一の話 and does not run into the colophon. Day 2 notes for the
build: this translation uses 『』 for speech (drop them with `say_fix`); VOICEVOX reads an unruby'd 芳一 as
ヨシカズ, so `say_fix` 芳一→ほういち; the general 女→おんな fix breaks 老女 and 女中頭 (`say_after` /
`say_fix`); 壇ノ浦, 安徳天皇 and 寺男 read correctly as kanji in both voices, but 処, 供を, その後を, 国中,
御帰り/御伝え/御考え/御上り need kana. After the story, confirm the order of 『怪談』 from a source before choosing
the next story (see "Story order" above).

### Other

- 夏目漱石『夢十夜』: 第一夜 to 第七夜 are done (2026-12-05 to 2026-12-08). Resume at 第八夜
  「床屋の敷居を跨いだら、白い着物を着てかたまっていた三四人が…」. (An older note said "paused at
  第六夜"; the published 2026-12-08 day covers 第六夜・第七夜.)
- The older short-story plan comes after 怪談. Its list was in the original log and is not recoverable
  from the day files.

## Vocabulary bank (since 2026-12-05)

| Word | Reading | Meaning | Day |
| --- | --- | --- | --- |
| 覗き込む | のぞきこむ | to peer into | 2026-12-05 |
| 鮮やか | あざやか | vivid, clear | 2026-12-05 |
| ねんごろに | ねんごろに | kindly, with care | 2026-12-05 |
| 一心に | いっしんに | earnestly | 2026-12-05 |
| 首肯く | うなずく | to nod | 2026-12-05 |
| 思い切った | おもいきった | resolute, bold | 2026-12-05 |
| 勘定する | かんじょうする | to count | 2026-12-05 |
| 欺く | あざむく | to deceive | 2026-12-05 |
| 拍子に | ひょうしに | at the moment of | 2026-12-05 |
| 暁 | あかつき | dawn | 2026-12-05 |
| 森閑 | しんかん | hushed | 2026-12-06 |
| 悟る | さとる | to realise | 2026-12-06 |
| 口惜しい | くやしい | vexing | 2026-12-06 |
| 辱める | はずかしめる | to humiliate | 2026-12-06 |
| 現前する | げんぜんする | to appear before one's eyes | 2026-12-06 |
| 忽然 | こつぜん | suddenly | 2026-12-06 |
| 好加減 | いいかげん | haphazard | 2026-12-06 |
| 打遣る | うっちゃる | to throw away | 2026-12-06 |
| 躊躇する | ちゅうちょする | to hesitate | 2026-12-06 |
| 際どい | きわどい | a close call | 2026-12-06 |
| 嘲る | あざける | to mock | 2026-12-06 |
| 据える | すえる | to set firmly | 2026-12-07 |
| 澄ます | すます | to look unconcerned | 2026-12-07 |
| 頬張る | ほおばる | to stuff one's cheeks | 2026-12-07 |
| 遠慮 | えんりょ | restraint | 2026-12-07 |
| 生擒（生け捕り） | いけどり | capturing alive | 2026-12-07 |
| 素樸（素朴） | そぼく | simple, artless | 2026-12-07 |
| 屈服する | くっぷくする | to submit | 2026-12-07 |
| 一応 | いちおう | for the time being | 2026-12-07 |
| 狼狽える | うろたえる | to be flustered | 2026-12-07 |
| 勇ましい | いさましい | brave, stirring | 2026-12-07 |
| しきりなしに | しきりなしに | incessantly | 2026-12-07 |
| 真似 | まね | imitation | 2026-12-07 |
| 評判 | ひょうばん | reputation | 2026-12-08 |
| 下馬評 | げばひょう | idle speculation | 2026-12-08 |
| 拵える | こしらえる | to make | 2026-12-08 |
| 相違ない | そういない | must be | 2026-12-08 |
| 頓着 | とんじゃく | heed | 2026-12-08 |
| 無造作 | むぞうさ | casual, offhand | 2026-12-08 |
| 疑念 | ぎねん | doubt | 2026-12-08 |
| 怪訝 | けげん | puzzled | 2026-12-08 |
| 心細い | こころぼそい | forlorn | 2026-12-08 |
| 際限 | さいげん | limit, end | 2026-12-08 |
| 刹那 | せつな | instant | 2026-12-08 |
| 後悔 | こうかい | regret | 2026-12-08 |
| 怨霊 | おんりょう | vengeful ghost | 2026-12-09 |
| 祟る | たたる | to haunt, curse | 2026-12-09 |
| 凌駕する | りょうがする | to surpass | 2026-12-09 |
| 招じる | しょうじる | to invite in | 2026-12-09 |
| 檀家 | だんか | temple parishioner family | 2026-12-09 |
| 跫音 | あしおと | sound of footsteps | 2026-12-09 |
| 無作法 | ぶさほう | rude | 2026-12-09 |
| 威嚇 | いかく | threat | 2026-12-09 |
| 即刻 | そっこく | at once | 2026-12-09 |
| 巧者 | こうしゃ | skilful | 2026-12-09 |
| 見当が付かない | けんとうがつかない | to have no idea | 2026-12-09 |
| 証拠 | しょうこ | proof | 2026-12-09 |
| 用向き | ようむき | business, errand | 2026-12-10 |
| 賞讃（称賛） | しょうさん | praise | 2026-12-10 |
| 囁く | ささやく | to whisper | 2026-12-10 |
| 苦悶 | くもん | agony | 2026-12-10 |
| 由 | よし | (that) it is said | 2026-12-10 |
| 口外する | こうがいする | to let out a secret | 2026-12-10 |
| 言い逭れる（言い逃れる） | いいのがれる | to answer evasively | 2026-12-10 |
| 跟ける | つける | to follow, shadow | 2026-12-10 |
| 吃驚 | びっくり | surprise | 2026-12-10 |
| 無気味（不気味） | ぶきみ | eerie | 2026-12-10 |
| 容赦 | ようしゃ | pardon, leniency | 2026-12-10 |
| 説き明かす | ときあかす | to explain fully | 2026-12-10 |
| 常夏 | とこなつ | everlasting summer | 2026-12-16 |
| 現出する | げんしゅつする | to bring into being, to produce (a scene) | 2026-12-16 |
| 対照 | たいしょう | contrast | 2026-12-16 |
| 享楽する | きょうらくする | to enjoy, to take pleasure in | 2026-12-16 |
| 著しい | いちじるしい | striking, marked, remarkable | 2026-12-16 |
| 凝結核 | ぎょうけつかく | condensation nucleus | 2026-12-16 |
| 清浄 | せいじょう | clean, pure | 2026-12-16 |
| 汚染 | おせん | pollution, contamination | 2026-12-16 |
| 略称 | りゃくしょう | abbreviated name | 2026-12-16 |
| 熔岩 | ようがん | lava | 2026-12-16 |
| 凝縮する | ぎょうしゅくする | to condense | 2026-12-16 |
| 道楽 | どうらく | hobby, indulgence, pastime | 2026-12-16 |
| 死骸 | しがい | dead body, corpse | 2026-12-22 |
| 隔たる | へだたる | to be distant, to be separated | 2026-12-22 |
| 人気 | ひとけ | sign of people about (not にんき 'popularity') | 2026-12-22 |
| 携える | たずさえる | to carry with one | 2026-12-22 |
| 盗人 | ぬすびと | thief, robber | 2026-12-22 |
| 因縁 | いんねん | fate, karmic connection | 2026-12-22 |
| 徘徊する | はいかいする | to prowl, to wander about | 2026-12-22 |
| 仕業 | しわざ | (someone's) doing, usually something bad | 2026-12-22 |
| 差出がましい | さしでがましい | forward, presumptuous | 2026-12-22 |
| 遺恨 | いこん | grudge, lasting resentment | 2026-12-22 |
| 勝気 | かちき | strong-minded, unyielding | 2026-12-22 |
| 行方 | ゆくえ | whereabouts | 2026-12-22 |
| 帰途（歸途） | きと | the way home, return journey | 2026-12-23 |
| 隔世の感 | かくせいのかん | the feeling of a different age, of how much has changed | 2026-12-23 |
| 繁昌する | はんじょうする | to flourish, prosper (also 繁盛) | 2026-12-23 |
| 丘陵 | きゅうりょう | hills, rolling hills | 2026-12-23 |
| 点在する（點在） | てんざいする | to be dotted about | 2026-12-23 |
| 面影 | おもかげ | trace, vestige; look (of the past) | 2026-12-23 |
| 豪華 | ごうか | luxurious, gorgeous | 2026-12-23 |
| 渚 | なぎさ | water's edge, beach | 2026-12-23 |
| 占有する | せんゆうする | to occupy, have exclusive possession of | 2026-12-23 |
| いわば | いわば | so to speak, as it were | 2026-12-23 |
| 潟 | かた | lagoon | 2026-12-23 |
| 爆音 | ばくおん | roar of an explosion or engine | 2026-12-23 |
| 小競り合い（小競合） | こぜりあい | skirmish, minor clash | 2026-12-24 |
| 独り合点 | ひとりがてん | jumping to a conclusion on one's own | 2026-12-24 |
| 出不精 | でぶしょう | disinclined to go out, stay-at-home | 2026-12-24 |
| 陰影 | いんえい | shading, light and shadow | 2026-12-24 |
| 奇襲 | きしゅう | surprise attack | 2026-12-24 |
| 撃沈する | げきちんする | to sink (a ship) by attack | 2026-12-24 |
| 絶叫する | ぜっきょうする | to scream, to shout at the top of one's voice | 2026-12-24 |
| 平然 | へいぜん | calm, unconcerned | 2026-12-24 |
| 編隊 | へんたい | formation (of aircraft) | 2026-12-24 |
| 敢行する | かんこうする | to carry out boldly, despite danger | 2026-12-24 |
| 誤認する | ごにんする | to mistake (A for B) | 2026-12-24 |
| 途絶 | とぜつ | being cut off, ceasing (of contact) | 2026-12-24 |

Also seen in review questions before 2026-12-05: 無論, 枕元.

## Grammar covered

| Point | Form | Day |
| --- | --- | --- |
| とうてい〜ない | とうてい + negative | 2026-12-05 |
| 〜うちに（変化が起こる間） | V辞書形／Vている + うちに | 2026-12-05 |
| 〜はずはない（〜ぬはずはなかろう） | Vない形＋はずはない | 2026-12-06 |
| 〜や否や | V辞書形＋や否や | 2026-12-06 |
| 〜ながら（逆接） | 名詞／形容詞語幹＋ながら | 2026-12-07 |
| 〜ずに（〜ないで） | Vない形＋ずに | 2026-12-07 |
| 〜までだ（〜までのことだ） | V辞書形／た形＋までだ | 2026-12-08 |
| 〜さえ | 名詞（＋助詞）＋さえ | 2026-12-08 |
| 〜に外ならない | 名詞＋に外ならない | 2026-12-09 |
| 〜得る／〜得ない | Vます形＋得る／得ない | 2026-12-09 |
| 〜に（も）かかわらず（〜に拘らず） | 名詞／普通形＋にもかかわらず | 2026-12-10 |
| 〜ずにはいられない | Vない形＋ずにはいられない | 2026-12-10 |
| 〜というよりも（〜というより） | 名詞／普通形＋というより（も） | 2026-12-16 |
| いくら〜ても／でも | いくら＋動詞・形容詞のて形＋も／名詞・ナ形容詞＋でも | 2026-12-16 |
| 〜に違いない（〜に違いございません） | 普通形（名詞・ナ形容詞は「だ」なし）＋に違いない | 2026-12-22 |
| 〜ばかりか（〜まで／も） | 名詞／普通形（ナ形容詞は「な」）＋ばかりか、〜まで・も | 2026-12-22 |
| 〜がち（〜勝ち） | Vます形／名詞＋がち | 2026-12-23 |
| 〜わけである（〜わけだ） | 普通形＋わけだ | 2026-12-23 |
| 〜たりとも | 一＋助数詞＋たりとも、〜ない | 2026-12-24 |
| 〜くせに | 普通形（ナ形容詞な／名詞の）＋くせに | 2026-12-24 |

Mentioned in N1 lines but not taught as a point: 〜に相違ない (taught as vocab), 〜とさえ, 〜すら, 定めし〜であろう.

## Log

| Date | Day | Part | New words | Grammar | Audio |
| --- | --- | --- | --- | --- | --- |
| 2026-12-24 | 真珠 1 | ハワイ奇襲の日（抜粋）: 小田原の朝, 真珠湾の夜 | 12 | 〜たりとも, 〜くせに | yes |
| 2026-12-23 | 百日物語 2 | ホノルル (third Hawaii essay; work finished) | 12 | 〜がち, 〜わけである | yes |
| 2026-12-22 | 藪の中 1 | 四人の証言（木樵り・旅法師・放免・媼） | 12 | 〜に違いない, 〜ばかりか | yes |
| 2026-12-16 | 百日物語 1 | ハワイの色・ハワイの雪 | 12 | 〜というよりも, いくら〜ても／でも | yes |
| 2026-12-10 | 怪談 2 | 耳無芳一の話（二）, paras 11–32 | 12 | 〜にかかわらず, 〜ずにはいられない | yes |
| 2026-12-09 | 怪談 1 | 耳無芳一の話（一）, paras 0–10 | 12 | 〜に外ならない, 〜得る／得ない | yes (recorded later the same day) |
| 2026-12-08 | 夢十夜 4 | 第六夜・第七夜 | 12 | 〜までだ, 〜さえ | yes |
| 2026-12-07 | 夢十夜 3 | 第四夜・第五夜 | 12 | 〜ながら, 〜ずに | yes |
| 2026-12-06 | 夢十夜 2 | 第二夜・第三夜 | 11 | 〜はずはない, 〜や否や | yes |
| 2026-12-05 | 夢十夜 1 | 第一夜 | 10 | とうてい〜ない, 〜うちに | yes |

2026-12-09 notes: the day was first published text-only on an earlier claude.ai reading page, because
the audio tools were not found. The site then moved to this repository and GitHub Pages. Later that
day it was recorded (13 reading fixes, see `claude/japanese-reading-audio.md`), and the second voice
became VOICEVOX:青山龍星 (`ryusei`) for all five days. Every day now has a picture in `art.json`.

2026-12-23 notes: built in a cloud session on request ("expand Hawaii"). The text keeps Aozora's old-form kanji;
`say` maps them to modern forms through `say_fix`. Reading fixes needed for one voice only: 丘陵地 and 點在 kept as
kanji (Kokoro), うんと、かねを and へい地 (VOICEVOX read 金 as キン and 平地 as ヒラチ). The picture
and a second recording were added later the same day on the Mac. Picture: Waikiki, c. 1956 (U.S. Navy), closer to the
essay's date than the 1941 Pearl Harbor view first proposed. Both voices were re-recorded after a check of the engine
readings: 十二月八日 in kana was split as じゅうにが・つようか, so it stays kanji; 陽光の下 is のもと (VOICEVOX read
した); その後の is そのごの (Kokoro read そのあと); 政廳, 單色, 占有, 隔世, 米本土, 全海岸線 and 紙屑 stay kanji.

2026-12-24 notes: the first text in old kana spelling. `say_fix` turns it into modern spelling; つた/つて, ゐ, やう and the ／＼
repeat mark each need an entry. The cut between the extracts is a line （中略） in the source file. The notes and
works.json say where the story follows the wartime account and not the facts.

2026-12-23 site change: the vocabulary clips in the female voice are now VOICEVOX:四国めたん with accents set by hand
(`lessons/accents.json`, `tools/gen_words.py`), because Kokoro garbled single words. Every lesson has three or four extra
pictures (`more` in `art.json`), shown before the text and beside it. New lessons need both.
