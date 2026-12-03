"""Offline bilingual concept retrieval. No external API, embeddings, or paid calls.
Concepts are editorially assigned to each source; explicit filters stay mandatory.
"""
import re, unicodedata
from difflib import SequenceMatcher
from functools import lru_cache

# Labels share a controlled vocabulary with catalog.py. Do not expand recursively:
# a match for stress must not make every question about relationships relevant.
ALIASES = {
'親密關係':'伴侶 夫妻 婚姻 婚姻關係 情侶 戀愛 愛情 感情 親密 intimate intimacy partner spouse marriage romantic relationship couple',
'關係':'人際 相處 與人互動 人際關係 社交 interpersonal relationships relation social interaction',
'連結':'拉近距離 互相了解 深入認識 建立連結 連結 連繫 有品質的相處 相聚 陪伴 connection connect bonding quality time',
'界線':'界線 界限 邊界 拒絕 說不 討好 自我保護 單方面 單向付出 不舒服 情緒勒索 boundaries boundary say no one-sided toxic red flags people pleasing',
'勇氣':'勇氣 跨出舒適圈 嘗試新事物 冒險 勇敢 克服挑戰 courage brave bravery comfort zone risk',
'同儕':'同儕 同儕壓力 從眾 同學 peer pressure peers classmates',
'選擇':'選擇 決定 抉擇 決策 兩難 choose choice choices decision decisions dilemma',
'成長':'成長 進步 成熟 人生功課 人生教訓 growth growing improve improvement mature life lessons',
'挫折':'挫折 失敗 低潮 困難 難關 困境 艱難 挑戰 不順 struggle hardship failure failures difficult frustration frustrated setback setbacks',
'童年':'童年 小時候 兒時 成長經驗 childhood younger child memories',
'創傷':'創傷 療癒 受傷 過往傷痛 trauma traumatic unhealed haunting healing',
'自我認識':'自我認識 認識自己 了解自己 自我探索 自我覺察 性格 個性 特質 自己是誰 self discovery self-awareness self awareness identity personality traits describe yourself',
'情緒':'情緒 心情 感受 心煩 焦躁 心情不好 emotional emotion emotions feelings feel upset frustration frustrated restless mood',
'失落':'失落 哀傷 悲傷 喪親 離別 失去親人 grief loss bereavement loved ones mourning',
'生命':'生命 死亡 人生最後 臨終 離世 生死 death die dying mortality deathbed legacy',
'性':'性生活 性滿足 性需求 性關係 sexually fulfilled sexual fulfillment sex life sexuality',
'壓力':'壓力 紓壓 舒壓 減壓 壓力管理 緊繃 焦慮 擔心 超載 負荷 倦怠 stress stressors stressed stressful anxious anxiety worry worries burnout overwhelmed overload',
'照顧':'照顧他人 照顧者 照護 caregiving caretaker caretaking caregiver',
'拖延':'拖延 延後 拖著不做 遲遲未做 procrastination procrastinate postponing postpone putting off',
'創造力':'創造力 創意 創作 創造 想像力 點子 create creativity creative creating maker',
'信念':'信念 限制信念 限制性信念 固有信念 既有信念 心理提問 信念清理 清理信念 鬆動信念 转念 轉念 卡住 想不開 beliefs belief limiting beliefs mindset stuck reframing',
'Access Bars':'Access Bars access consciousness bars 巴士 巴斯 能量提問',
'價值觀':'價值觀 重視 最重要 原則 信念 priorities values important meaningful principles believe',
'自我價值':'自我價值 自信 沒自信 自卑 不安全感 自我懷疑 肯定自己 self worth self-worth confidence insecurity insecure self doubt self-doubt not good enough',
'職涯':'職涯 職業 工作 上班 事業 職場 生涯 轉職 career careers work working workplace job jobs company profession business',
'生活平衡':'生活平衡 工作生活平衡 工作與生活 平衡 工作太忙 work life balance work-life balance overwork balance',
'同理心':'同理心 同理 共感 體貼 感同身受 empathy empath empathic empathetic warmth',
'支持':'支持 依靠 依賴 支援 後盾 陪伴 社會支持 support count on rely on loved by help',
'休息':'休息 放鬆 放空 充電 恢復精神 恢復能量 喘口氣 紓壓 舒壓 冷靜 平靜 鬆一口氣 relax relaxing relaxation rest recharge recharging calm unwind energy recovery batteries',
'自我照顧':'自我照顧 照顧自己 善待自己 愛自己 自愛 保養 紓壓 舒壓 放鬆 self care self-care wellbeing well-being wellness take care of yourself recharge',
'衝突':'衝突 爭執 吵架 爭吵 意見不同 分歧 不合 摩擦 化解衝突 conflict conflicts disagreement disagree argument arguments fighting fight grudge apologize',
'放下':'放下 釋懷 原諒 放手 怨恨 forgiveness forgive letting go let go grudge resentment',
'滿足':'滿足 滿意 幸福 現況 happy with satisfied satisfaction contentment fulfilled',
'正念':'正念 活在當下 當下 覺察 靜心 冥想 專注 此刻 mindfulness mindful present presence meditation now check in',
'健康':'健康 睡眠 睡覺 飲食 營養 喝水 身體 健康狀態 health healthy sleep sleeping nutrition hydration body symptoms',
'習慣':'習慣 壞習慣 行為模式 慣性 規律 habits habit patterns routine repeating',
'自我破壞':'自我破壞 自我阻礙 自我設限 自我傷害 自毀 逃避 sabotaging sabotage self-sabotage self-destructive run away avoidance',
'直覺':'直覺 內心 跟隨內心 聽從內心 順從內心 gut feeling intuition heart instinct instincts',
'貢獻':'貢獻 付出 助人 回饋 社會參與 讓世界更好 contribution contribute contributing volunteering world a better place impact',
'意義':'意義 人生方向 使命 活著的意義 存在的意義 意義感 人生目的 meaning meaningful purpose living existing life direction',
'想像':'想像 理想 如果可以 未來想像 imagine imagination ideal dream if you could',
'韌性':'韌性 復原力 復原 逆境 因禍得福 一線希望 轉念 正向 樂觀 希望 resilience resilient silver lining blessing in disguise positive optimism hope',
'溝通':'溝通 對話 說話 表達 交流 分享 表達需求 conversation conversations communication communicate talking expressing expression dialogue',
'傾聽':'傾聽 聆聽 聽別人說 被聽見 listening listen heard versus talking',
'活力':'活力 能量 精力 有精神 充滿生命力 充滿能量 元氣 alive energize energizes energized energy vitality',
'目標':'目標 計畫 規劃 下一步 行動計畫 夢想 想做的事 goals goal plans planning next steps dreams aspirations future',
'關愛':'關愛 表達愛 被愛 愛的語言 愛的表達 關心 愛意 love languages expressions of love affection gestures loved compliment compliments',
'改變':'改變 改善 調整 突破 改掉 變好 change changes changing improve improvement',
'善意':'善意 善行 友善 小善舉 kindness kind caring generous generosity',
'感恩':'感恩 感謝 珍惜 知足 美好事物 好事 grateful gratitude appreciate appreciation thankful thanks good things',
'信任':'信任 安全感 安心 信賴 互信 心理安全 trust trusting trustworthy safe safety psychological safety count on',
'熱情':'熱情 喜歡的事 投入 忘記時間 心流 興致 passionate passion passions flow alive lose track of time',
'心流':'心流 忘記時間 專心投入 沉浸 flow lose track loose track time flies',
'動機':'動機 動力 激勵 沒動力 提不起勁 motivation motivate motivates demotivates unmotivated drive',
'誠信':'誠信 誠實 說謊 道歉 言行一致 integrity honest honesty white lie lies lying apologize',
'自我接納':'自我接納 接納自己 自我疼惜 自我慈悲 善待自己 自我批評 內在批判 內在挑剔 喜歡自己 自己犯錯 self acceptance self-acceptance self compassion self-compassion inner critic comfortable skin love yourself error mistake compliment yourself',
'獨處':'獨處 獨自 一個人 孤單 孤獨 alone alone-time solitude lonely loneliness independence',
'領導':'領導 領導者 主管 帶人 上司 老闆 leadership leader leaders manager boss',
'恐懼':'恐懼 害怕 擔憂 不敢 拒絕的恐懼 害怕失敗 fear fears afraid rejection insecurity',
'冒牌者心態':'冒牌者 冒牌者症候群 不配得 冒牌貨 imposter impostor syndrome',
'需求':'需求 需要 想要 說不出口 needs need unmet needs want expressing',
'永續':'永續 環境 環保 減碳 sustainable sustainability environmental eco green choices',
'影響':'影響 榜樣 啟發 啟蒙 建議 impact influence influential advice leader role model',
'後悔':'後悔 遺憾 懊悔 錯失 regret regrets regretted regretting worst decision',
'信仰':'信仰 信念 宗教 靈性 更高力量 faith religion religious spirituality spiritual higher power afterlife',
'家庭':'家庭 家人 父母 爸爸 媽媽 親子 家 家事 family families parent parents mother father mom dad home chores',
'生活':'生活 日常 日子 日常生活 life daily everyday day living',
'回顧':'回顧 回想 過去 經驗 反思 回憶 回首 回望 reflection reflect reflecting retrospective past last year memories remember younger self',
'憤怒':'憤怒 生氣 怒氣 發怒 火大 angry anger mad furious',
'快樂':'快樂 開心 笑 歡樂 幸福感 快樂時光 happy happiest happiness fun joy joyful laugh laughing laughter',
'感官':'感官 氣味 聲音 嗅覺 聽覺 smell sound sensory senses',
'興趣':'興趣 嗜好 休閒 玩 玩樂 樂趣 hobby hobbies enjoy enjoyment fun free time favorite activities',
'優勢':'優勢 長處 優點 擅長 才能 天賦 能力 強項 strength strengths talent talents good at proud qualities skill valuable',
'成就':'成就 成功 驕傲 自豪 亮點 高光時刻 accomplishments achievement achievements success successful proud highlights',
'歸屬':'歸屬 歸屬感 家的感覺 家庭傳統 文化 國家 belonging traditions tradition country home feel like',
'比較':'比較 羨慕 嫉妒 攀比 envy jealous jealousy comparison compare',
'友誼':'友誼 朋友 友情 同學 好朋友 friend friends friendship friendships classmates',
'金錢':'金錢 花錢 消費 財務 理財 錢 money spending spend financial finance budget',
'操控':'操控 煤氣燈 情緒勒索 扭曲事實 懷疑自己 gaslight gaslighting manipulate manipulation controlling',
'成癮':'成癮 上癮 依賴 戒除 戒癮 addiction addictions addicted dependency dependence',
'控制':'控制 掌控 控制欲 過度控制 overcontrolling control controlling micromanage',
'隱私':'隱私 祕密 秘密 私密 不想說 隱藏 secrets secret privacy private confidential',
'求助':'求助 求援 請求幫忙 尋求協助 asking for help ask for help seek help support',
'回憶':'回憶 紀念物 珍藏 珍惜的東西 最珍貴 possession prized possession memories sentimental keepsake',
}
# Phrases are kept intact, with additional word aliases for English. Avoid matching
# English aliases inside other words ("sex" must not match "Sussex").
EN_PHRASES = ['peer pressure','comfort zone','self discovery','self awareness','self worth','self doubt','not good enough','work life balance','work-life balance','count on','rely on','self care','take care of yourself','let go','letting go','inner critic','love languages','higher power','ask for help','asking for help','quality time','red flags','silver lining','blessing in disguise','life direction','next steps','psychological safety','lose track of time','good at','free time']
STOP_WORDS=set('i me my myself we our you your how what why when who which want would could can the a an to for of in on at with is are do does be about some something feel feeling things question questions card cards find show help please and or have has it this that more'.split())
ZH_STOP=['我想找','幫我找','帮我找','想找一些','有沒有','有没有','適合','适合','相關','相关','問題','问题','提問','提问','卡片','一些','可以','如何','怎麼','怎么','什麼','什么','想要','一個','一个','關於','关于','讓我','让我','讓大家','讓孩子','讓對方','的','了','嗎','呢','是','和','與','在','我','你','他']
SIMPLIFIED=str.maketrans('压绪关爱亲虑惧习惯学职业选择长边际冲突沟谢谢忆顾梦标动创伤惫独处乐愤恶虑钱财体觉观话达说帮问题适应场讲实听龄岁孩为让过后个会认识长愿愿愿轻松争执认同担忧强项', '壓緒關愛親慮懼習慣學職業選擇長邊際衝突溝謝謝憶顧夢標動創傷憊獨處樂憤惡慮錢財體覺觀話達說幫問題適應場講實聽齡歲孩為讓過後個會認識長願願願輕鬆爭執認同擔憂強項')

def normalize(s):
 return ' '.join(unicodedata.normalize('NFKC',s).casefold().translate(SIMPLIFIED).split())

def contains(text,alias):
 if re.fullmatch(r'[a-z][a-z -]*',alias): return bool(re.search(r'(?<![a-z])'+re.escape(alias)+r'(?![a-z])',text))
 return alias in text

@lru_cache(maxsize=512)
def query_concepts(query):
 text=normalize(query); found=set(); chinese_matches=[]
 for concept,aliases in ALIASES.items():
  choices=[concept]+aliases.split()
  # Split() handles CJK aliases and single English words; phrases additionally
  # handled from the curated phrase list below when present in this concept.
  common={'life','self','time','quality','yourself','on','in','at','off','up','out','the','a','of','for','to','with','by','and','or','feel','feeling','things','world','better','place','one','sided','good','not','enough','worth','doubt','balance','work-life','care','take','let','go','letting','inner','critic','higher','power','comfort','zone','lose','loose','track','ask','asking','help','prized','possession','free','as','loved','love','languages','expressions','red','flags','silver','lining','blessing','disguise','next','steps','direction','psychological','safety','role','model','like','home','country','choices','mean','heart'}
  choices=[a for a in choices if a not in common]
  choices += [p for p in EN_PHRASES if p in aliases]
  for a in choices:
   a=normalize(a)
   if len(a)<2: continue
   if re.search('[\u3400-\u9fff]',a):
    pos=text.find(a)
    while pos>=0:
     chinese_matches.append((pos,pos+len(a),concept));pos=text.find(a,pos+1)
   elif contains(text,a): found.add(concept)
 # Longest CJK expression wins when a shorter alias is fully inside it.
 for start,end,concept in chinese_matches:
  if not any(a<=start and b>=end and b-a>end-start for a,b,_ in chinese_matches): found.add(concept)
 return frozenset(found)

@lru_cache(maxsize=512)
def meaningful_terms(query):
 text=normalize(query)
 for x in sorted(ZH_STOP,key=len,reverse=True): text=text.replace(x,' ')
 return [x for x in re.findall(r'[a-z]+|[\u3400-\u9fff]+',text) if len(x)>1 and x not in STOP_WORDS]

def score(v,query):
 q=normalize(query)
 if not q:return 1.0
 # A card ID query stays precise; fuzzy matching IDs would hide lookup mistakes.
 if re.fullmatch(r'[a-z]+(?:-[a-z0-9]+)*-\d+(?:-v\d+)?',q):
  return 1000.0 if q in (v['card_id'].casefold(),v['id'].casefold()) else 0.0
 zh=normalize(v['zh']);en=normalize(v['en']);topics=set(v['topics']);text=zh+' '+en+' '+normalize(' '.join(topics))
 direct=120.0 if q in zh or q in en else 80.0 if q in text else 0.0
 wanted=query_concepts(q)
 # Explicit editorial topics from the source augment editable user labels. Child
 # adaptations use their own labels/text, rather than adult parent concepts.
 labels=topics|set(v.get('search_concepts',[]))
 overlap=wanted.intersection(labels)
 concept_score=65.0*len(overlap)/max(1,len(wanted)) if overlap else 0.0
 terms=meaningful_terms(q); term_hits=sum(1 for t in terms if contains(text,t))
 token_score=35.0*term_hits/max(1,len(terms))
 # Chinese long descriptions can share relevant fragments without exact words.
 grams={t[i:i+2] for t in terms if re.fullmatch('[\u3400-\u9fff]+',t) for i in range(len(t)-1)}
 gram_hits=sum(g in text for g in grams)
 gram_score=20.0*gram_hits/max(1,len(grams)) if gram_hits>=2 else 0.0
 # Typo tolerance for English vocabulary only, not arbitrary Chinese neighbors.
 words=set(re.findall('[a-z]+',en)); typo_hits=sum(any(SequenceMatcher(None,t,w).ratio()>=.84 for w in words if abs(len(w)-len(t))<=2) for t in terms if re.fullmatch('[a-z]{5,}',t))
 typo_score=18.0*typo_hits/max(1,len(terms))
 total=direct+concept_score+token_score+gram_score+typo_score
 # At least one known concept, one meaningful term, or two matching bigrams.
 return round(total,4) if direct or overlap or term_hits or gram_hits>=2 or typo_hits else 0.0
