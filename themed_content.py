"""Editorially authored application questions, not quoted book exercises."""
COLLECTIONS = [
 dict(id='self',title='對自我的提問',subtitle='在生活與關係裡，重新認識自己',icon='◉',description='以既有 200 筆來源的反思意圖為起點，重新編寫中英問句。原始內容僅保留於管理與歷史記錄。'),
 dict(id='work',title='工作與企業團隊',subtitle='讓合作、信任與共同學習發生',icon='▦',description='用於團隊暖身、協作、主管對話、衝突釐清與工作復盤。先看制度與資源，也看自己的反應。'),
 dict(id='agility',title='情緒敏捷力',subtitle='看見情緒，選擇有價值的行動',icon='≈',description='從接觸感受、與想法拉開距離，到釐清價值與小步行動。題目為新編應用練習，概念參照 Susan David 的 Emotional Agility。'),
 dict(id='parents',title='家長 ARC × RECODE',subtitle='從教養反應，看見真實的自己',icon='⌂',description='不把焦點只放在改變孩子。透過六階段理解情緒背後的需要與保護，鬆動信念，創造新的回應與親子關係。'),
 dict(id='students',title='學生探索',subtitle='認識興趣、優勢與下一個方向',icon='✧',description='從日常的好奇與投入開始，辨認自己的聲音，設計小實驗；不急著替未來貼上唯一答案。'),
 dict(id='bars',title='Bars 信念提問',subtitle='鬆動看法，練習更多選擇',icon='◇',description='整理 Access Bars／Access Consciousness 官方、講師與第三方公開提問方向，口語改編為自問練習。每題附來源，可依信念、可能性、選擇等主題挑選。不含清理咒語；不是官方教材或心理治療。'),
]
RECODE_STAGES=[('R','Recognize','看見反應'),('E1','Explore','探索需要'),('C','Clarify','釐清恐懼'),('O','Open','打開可能'),('D','Design','重組信念'),('E2','Embody','活出選擇')]
EA_STAGES=[('show','Showing Up','接觸感受'),('step','Stepping Out','拉開距離'),('why','Walking Your Why','走向價值'),('move','Moving On','小步實踐')]
# Format: question ZH | newly authored English | topic labels.
WORK='''開始今天的合作前，你希望夥伴先知道你哪個工作習慣？|What work habit would you like your teammates to know before collaborating today?|合作,自我認識
最近一次合作順利，是大家做對了哪些小事？|What small things helped a recent collaboration go well?|合作,回顧
什麼樣的求助訊號，能讓你知道同事需要支援，而不必等到最後？|What signal would help you notice a teammate needs support before it becomes urgent?|合作,求助
當一個決定需要多方參與，誰的觀點還沒有被帶進來？|Whose perspective is still missing from a decision involving several people?|合作,傾聽
在我們的團隊裡，說出「我不知道」通常會得到怎樣的回應？|How does our team usually respond when someone says they do not know?|信任,學習
有哪些分工的假設，我們以為彼此知道，卻從未說清楚？|Which assumptions about responsibilities have we never made explicit?|合作,溝通
這次交接，接手的人最需要知道哪一項背景？|What background information would most help the person receiving this handover?|合作,溝通
如果夥伴的做法和你不同，你會先想了解什麼，再判斷好不好？|What would you want to understand before judging a teammate's different approach?|衝突,傾聽
一個反覆發生的問題裡，哪些來自個人習慣，哪些來自流程設計？|Which parts of a recurring problem come from individual habits, and which from process design?|合作,改變
目前的工作量與期限，在哪裡出現了不容易說出口的落差？|Where is there an unspoken gap between workload and available time?|壓力,界線
要讓你更安心提出不同意見，團隊可以改變哪個具體做法？|What specific change would help you feel safer voicing a different opinion?|信任,界線
如果把「他不配合」換成可觀察的行為，我們實際看見什麼？|What observable behavior are we referring to when we say someone is uncooperative?|衝突,自我認識
我們對這個成果的期待，哪些已經一致，哪些仍需要協商？|Which expectations for this outcome are shared, and which still need negotiation?|合作,目標
這場會議結束時，什麼決定需要有明確的負責人與回看時間？|Which decision needs a clear owner and review time before this meeting ends?|合作,行動
你曾收到哪種回饋，讓你比較願意嘗試調整？|What kind of feedback has made you willing to try an adjustment?|溝通,成長
當同事沒有立刻回覆，你有哪些尚未確認的解釋？|What unverified explanations do you have when a colleague does not reply promptly?|信任,自我認識
身為主管，你有哪個善意安排，可能縮小了夥伴的選擇空間？|As a manager, which well-intended arrangement might limit a teammate's choices?|領導,界線
團隊現在最缺的是能力、資訊、時間，還是決策權？你怎麼知道？|Does the team most need skills, information, time, or decision authority, and how do you know?|領導,合作
回顧一次失誤，我們能學到什麼，而不必先找一個人承擔所有責任？|What can we learn from a mistake before placing all responsibility on one person?|學習,信任
哪個我們一直沿用的規則，現在可以用小範圍實驗重新檢視？|Which longstanding rule could we reexamine through a small experiment?|改變,學習
如果這次只能做好一件事，哪件事最貼近團隊真正的任務？|If we could do one thing well this time, which would best serve our shared purpose?|目標,價值觀
你願意讓夥伴如何提醒你，才不會感到被公開羞辱？|How would you like a teammate to remind you without making you feel publicly shamed?|溝通,界線
為了兼顧成果與人的負荷，我們需要停止、減少或重新協商什麼？|What should we stop, reduce, or renegotiate to balance results and people's capacity?|生活平衡,壓力
下一次合作，我們各願意做哪一個可被觀察的小調整？|What observable small adjustment will each of us try in our next collaboration?|合作,行動'''
AGILITY={
'show':'''如果暫時不急著把感受變好，你會怎麼描述現在的內在天氣？|If you did not rush to improve your feelings, how would you describe your inner weather?|情緒,正念
你說自己「很糟」時，能否分辨裡面是失望、委屈、害怕，還是其他感受？|When you say you feel terrible, can you distinguish disappointment, hurt, fear, or something else?|情緒,自我認識
這個情緒出現時，身體哪裡最先提醒你？|Where in your body do you first notice this emotion?|情緒,健康
如果把感受當成一個值得聽見的訊息，它正在提醒你在意什麼？|If this feeling carried a message worth hearing, what might it reveal you care about?|情緒,需求
在承認自己難受的同時，你可以怎麼對自己少一點苛責？|How could you be less harsh with yourself while acknowledging your distress?|自我接納,情緒
你可以容許哪個感受先待在這裡，而不立刻判它對錯？|Which feeling could you allow to be here before judging it as right or wrong?|自我接納,情緒''',
'step':'''把「我就是失敗的人」改成「我注意到自己正在想……」之後，有什麼不同？|What changes when you say you notice a thought about failure rather than define yourself by it?|自我價值,自我認識
現在腦中最響亮的故事，是已確認的事實，還是一種解讀？|Is the loudest story in your mind a confirmed fact or an interpretation?|自我認識,直覺
如果坐到觀察者的位置，你會怎麼描述自己此刻的反應？|How would you describe your reaction from an observer's seat?|正念,自我認識
情緒想催你立刻做的事，和你可以選擇做的事，有沒有不同？|Is there a difference between what the emotion urges and what you can choose to do?|情緒,選擇
這個反覆出現的想法，有沒有必要每次都由你照單全收？|Must you accept this recurring thought as true every time it appears?|自我認識,改變
在回應之前，你可以怎麼為自己多留下一口呼吸的空間？|How could you give yourself one more breath of space before responding?|正念,休息''',
'why':'''即使這件事讓你不舒服，你仍希望自己在其中實踐哪種價值？|Despite the discomfort, what value would you like to practice in this situation?|價值觀,勇氣
你現在想證明自己是對的，還是想促成某種值得的關係？|Are you trying to prove yourself right or help create a relationship that matters?|價值觀,關係
哪個選擇比較貼近你想成為的人，而不只是讓此刻快點好過？|Which choice fits who you want to be rather than merely easing the moment?|價值觀,選擇
你嘴上說重要的事，在最近的時間安排裡有位置嗎？|Do the things you call important have a place in your recent schedule?|價值觀,生活平衡
如果不再用別人的稱讚當方向，你會想守住什麼？|What would guide you if you stopped steering by other people's praise?|自我價值,價值觀
你願意為哪個重要方向，接受一點可以承擔的不自在？|For which meaningful direction are you willing to accept some manageable discomfort?|勇氣,目標''',
'move':'''下一個小時裡，有哪個很小的行動能表達你真正重視的事？|What tiny action in the next hour could express what matters to you?|行動,價值觀
要讓新選擇比較容易發生，你可以先調整哪個環境線索？|What cue in your environment could make the new choice easier?|習慣,改變
如果把這次嘗試縮小到不必等狀態完美，第一步會是什麼？|What first step is small enough to try before you feel perfectly ready?|行動,勇氣
你如何知道自己是在練習新的回應，而不只是壓住原本的感受？|How would you know you are practicing a new response rather than suppressing a feeling?|情緒,行動
當你又回到舊習慣，可以如何重新開始，而不用把整次練習判成失敗？|How could you restart after an old habit returns without declaring the whole practice a failure?|韌性,習慣
你想在什麼時候回看這次行動，並觀察哪些具體變化？|When will you review this action, and what concrete changes will you observe?|行動,回顧'''}
PARENTS={
'R':'''孩子做了什麼，是你真的看見或聽見的？你接著做了什麼？|What did you actually see or hear your child do, and what did you do next?|自我認識,家庭
情緒上來時，你身體最先緊繃的是哪個地方？|Where does your body first tighten when your emotions rise?|情緒,正念
在想責備之前，你能先替此刻的感受取一個名字嗎？|Before you criticize, can you give your present feeling a name?|情緒,自我認識
如果把剛才的互動畫成慢動作，哪一刻你開始失去選擇的感覺？|If you replayed the interaction slowly, when did your sense of choice begin to shrink?|情緒,控制
現在比較需要先處理眼前的安全與作息，還是適合開始深入談話？|Does the moment call for immediate safety and routine needs, or is there room for a deeper conversation?|家庭,界線''',
'E1':'''孩子沒有照做時，你希望被滿足的是尊重、安心、合作，還是別的需要？|When your child does not comply, are you seeking respect, reassurance, cooperation, or another need?|需求,家庭
在你期待孩子改變的背後，有什麼自己的疲憊需要先被看見？|What exhaustion of your own needs acknowledgment behind your wish for your child to change?|自我照顧,需求
你想守護孩子的什麼？這和你要求的那個做法是一回事嗎？|What are you trying to protect for your child, and is it the same as the method you insist on?|需求,控制
你期待孩子理解你什麼，而這個期待是否已經說清楚？|What do you hope your child understands about you, and have you expressed it clearly?|需求,溝通
如果不靠孩子立刻配合，你還可以從哪裡獲得需要的支持？|Where else could you find support without relying on your child's immediate cooperation?|支持,需求''',
'C':'''如果孩子這次沒有照你的安排，你最擔心接下來會發生什麼？|If your child does not follow your plan this time, what do you fear will happen next?|恐懼,家庭
那個讓你害怕的結果，對你作為父母的自我評價意味著什麼？|What would that feared outcome mean for how you see yourself as a parent?|恐懼,自我價值
此刻的害怕，有多少來自眼前資訊，有多少連到你過去的經驗？|How much of this fear comes from current information, and how much from earlier experiences?|恐懼,童年
當你想把每個細節管好時，你正在努力避免哪種不確定？|What uncertainty are you trying to avoid when you manage every detail?|控制,恐懼
即使暫時找不到深層原因，你能否先承認自己現在需要休息或協助？|Even without a deeper explanation, can you acknowledge a need for rest or help now?|自我照顧,求助''',
'O':'''你心裡那句「好父母一定要……」，有哪些部分是信念，而不是事實？|Which parts of your rule that good parents must do something are beliefs rather than facts?|價值觀,自我認識
如果孩子的不同意見不是不尊重，還可能代表什麼？|If your child's disagreement is not disrespect, what else might it mean?|界線,溝通
除了「現在放手，以後就管不動」，還有哪些可能的發展？|What other outcomes are possible besides believing that allowing choice now means losing all influence later?|控制,想像
你曾在哪個例外中看見，孩子沒有被催促也願意負責？|When have you seen your child take responsibility without being pushed?|信任,回顧
這個「只有我盯著才會做好」的想法，有哪些支持證據，又有哪些反例？|What supports the belief that things work only under your supervision, and what contradicts it?|控制,信任
如果孩子目前缺的是能力或支持，而不是意願，你會怎麼重新理解這件事？|How would your understanding change if your child lacked skills or support rather than willingness?|同理心,學習
一位知道完整情況、又願意理解你的朋友，可能提供什麼不同視角？|What other perspective might a compassionate friend with the full picture offer?|支持,想像
你想保留的價值，有沒有不靠提高音量也能實踐的方式？|Could you practice the value you want to preserve without raising your voice?|價值觀,溝通
如果「有界線」和「願意傾聽」可以同時存在，你會看見哪些新選項？|What new options appear if boundaries and listening can coexist?|界線,傾聽
當你把「他就是故意」暫時改成「我還不知道原因」，接下來想問什麼？|What would you ask next if you replaced a verdict of deliberate misbehavior with uncertainty about the cause?|自我認識,溝通
這條教養規則是在保護現在的孩子，還是在延續過去對自己的要求？|Is this parenting rule protecting your child now or continuing an old demand placed on you?|童年,價值觀
如果不必在「全管」和「全放」之間選邊，還有哪個中間做法？|What middle option exists beyond controlling everything or letting everything go?|控制,界線
有哪些現實限制確實存在，需要協助，而不是只靠改變想法？|Which real constraints call for support rather than only a change of mindset?|支持,自我照顧
你願意暫時放下哪個定論，讓孩子有機會告訴你他的版本？|Which conclusion could you set aside long enough to hear your child's account?|傾聽,信任
如果新的信念要同時尊重你和孩子，它會比舊信念多容納什麼可能？|What additional possibilities would a new belief hold if it respected both you and your child?|價值觀,關係''',
'D':'''你想保留舊信念裡的哪個善意，又想拿掉哪個過度僵硬的條件？|What caring intention would you keep from the old belief, and what rigid condition would you release?|價值觀,改變
請試著寫一句你願意相信、也經得起現實檢驗的新理解。|What new understanding could you believe in and also test against reality?|自我認識,改變
如果新的回應要兼顧你的負荷與孩子的自主，它會怎麼說？|What could a new response sound like if it honored both your capacity and your child's autonomy?|界線,溝通
你希望這段親子關係長出什麼？哪個做法較能朝那個方向前進？|What do you want this relationship to grow into, and which response moves toward it?|關係,目標
面對同一件事，你能設計哪兩種不同做法，再比較各自的代價？|What two responses could you design for the same situation, and what would each cost?|選擇,行動''',
'E2':'''下次熟悉的情境出現時，你想先練習哪一句新的回應？|What new sentence would you like to try when the familiar situation returns?|行動,溝通
如果剛才已經對孩子說了重話，你願意如何承認影響並重新連結？|If you spoke harshly, how could you acknowledge the impact and reconnect?|關係,誠信
你可以和孩子約定哪個小實驗，讓彼此都知道界線與回看時間？|What small experiment could you agree on with clear boundaries and a time to review it?|信任,行動
這次嘗試後，你會觀察什麼，而不只看孩子是否立刻聽話？|What will you observe after this attempt beyond whether your child immediately obeys?|回顧,關係
若又回到舊反應，你如何照顧自己、承擔影響，再練一次？|If the old reaction returns, how can you care for yourself, take responsibility, and practice again?|韌性,自我照顧'''}
STUDENTS='''最近有哪件事，沒有人要求，你也會想自己去查或試試看？|What have you wanted to look up or try lately without anyone asking you to?|興趣,好奇
做什麼時，你會忘了看時間，而不是一直等結束？|What makes you lose track of time rather than wait for it to end?|興趣,心流
哪種問題會讓你忍不住想多問一句「為什麼」？|What kinds of questions make you want to ask one more why?|好奇,學習
如果暫時不看成績，你覺得自己在哪些事情上有進步？|What progress do you notice in yourself when you set grades aside?|優勢,成長
朋友通常會在什麼事情上找你幫忙？你怎麼看待這項能力？|What do friends usually ask your help with, and how do you see that ability?|優勢,友誼
你喜歡自己動手做、整理資訊、和人討論，還是其他學習方式？|Do you prefer making things, organizing information, talking with others, or another way of learning?|學習,自我認識
最近一次有成就感，不論大或小，是因為你做到了什麼？|What did you do the last time you felt a sense of achievement, however small?|成就,成長
有沒有一件事，你不一定擅長，卻還是很想繼續練？|What do you want to keep practicing even though you are not good at it yet?|熱情,學習
如果別人的期待先放一旁，你自己想多了解哪個領域？|What field would you want to explore if you set other people's expectations aside?|興趣,自主
在團體活動中，你通常喜歡扮演哪一種角色？|What role do you usually enjoy taking in group activities?|合作,自我認識
什麼樣的日常，會讓你覺得這一天過得值得？|What kind of day feels worthwhile to you?|價值觀,意義
你欣賞某個人時，真正吸引你的是他的名氣，還是某種做事方式？|When you admire someone, is it their fame or a way they act that appeals to you?|價值觀,影響
哪一次你以為自己做不到，後來卻發現還能再多試一步？|When did you find one more step was possible after thinking you could not do something?|勇氣,韌性
當你和別人比較時，有哪些屬於自己的進度被你忽略了？|What progress of your own do you overlook when comparing yourself with others?|比較,自我接納
現在對未來最想知道的一件事是什麼？你可以向誰了解？|What do you most want to know about your future options, and who could help you learn?|目標,求助
如果用一個下午體驗感興趣的方向，你想安排什麼小活動？|What small activity could let you explore an interest for one afternoon?|興趣,行動
在選課或社團之前，你想先確認哪三件事？|What three things would you want to learn before choosing a class or club?|選擇,學習
什麼情況下你比較敢說出自己的想法？|What conditions make it easier for you to share your own ideas?|信任,溝通
遇到不懂的事時，哪種求助方式讓你比較自在？|What way of asking for help feels comfortable when you do not understand something?|求助,學習
你想試的方向裡，哪些是好奇，哪些是怕讓別人失望？|Which possible directions come from curiosity, and which from fear of disappointing others?|興趣,自我認識
如果第一次嘗試沒有喜歡，你可以從中知道自己什麼？|What could you learn about yourself if you do not enjoy your first attempt?|成長,回顧
你可以怎麼向家人說明，自己還在探索，而不是已經決定一輩子？|How could you explain to your family that you are exploring rather than choosing your whole life?|家庭,溝通
接下來兩週，你願意為哪個興趣安排一個可以完成的小步驟？|What manageable step could you take toward an interest in the next two weeks?|目標,行動
回看這次探索，你想保留、調整或停止的是什麼？|Looking back on this exploration, what would you keep, change, or stop?|回顧,選擇'''

def authored_cards():
 out=[]
 def add(collection,prefix,text,stage='',framework=''):
  for i,line in enumerate(text.splitlines(),1):
   zh,en,tags=line.split('|');out.append(dict(id=f'{prefix}-{i:03d}',zh=zh,en=en,topics=tags.split(','),collections=[collection],stage=stage,framework=framework,source_title=next(x['title'] for x in COLLECTIONS if x['id']==collection)+'｜新編應用題'))
 add('work','WORK',WORK)
 for stage,text in AGILITY.items():add('agility','EA-'+stage.upper(),text,stage,'emotional-agility')
 for stage,text in PARENTS.items():add('parents','PAR-'+stage,text,stage,'arc-recode')
 add('students','STU',STUDENTS)
 return out

# Modern applications of the prior Laozi/Zhuangzi comparison, not ancient stages.
RECODE_GUIDES={
'R':dict(wisdom='觀己',lens='自知與成心',reference='《道德經》33章；《莊子・齊物論》',focus='看見自己的反應，也看見我用什麼預設解讀孩子。'),
'E1':dict(wisdom='守靜',lens='虛靜與心齋',reference='《道德經》15、16章；《莊子・人間世》',focus='暫緩定論，讓感受與需要有空間出現，不強迫自己立刻平靜。'),
'C':dict(wisdom='去執',lens='得失與控制的限制',reference='《道德經》29、44章；《莊子・外物》',focus='分辨可以負責、可以影響與不能掌握的事，不把所有困難歸咎自己。'),
'O':dict(wisdom='破限',lens='道樞、齊物與多種尺度',reference='《莊子・齊物論》《逍遙遊》《秋水》',focus='檢視唯一答案，尋找例外、其他視角與新的衡量方式；保留現實核對。'),
'D':dict(wisdom='化念',lens='減法式信念重組',reference='《道德經》48章；《莊子・大宗師》',focus='保留在意的價值，減去絕對要求；不必用另一句「一定」取代原本的「必須」。'),
'E2':dict(wisdom='順性',lens='無為與因其固然',reference='《道德經》10、64章；《莊子・養生主》《應帝王》',focus='依孩子的特性與現實條件提供支持，維持必要界線，減少不適合的強制。')}
PARENTS['O']+='''
除了成績和排名，你還能透過哪些具體經驗認識孩子正在發展的能力？|Beyond grades and rankings, what experiences could help you notice the abilities your child is developing?|優勢,學習
如果換一把衡量的尺，這個你認為「沒有用」的特質，在什麼情境可能有意義？|With a different measure, in what context might a trait you dismiss as useless become meaningful?|價值觀,想像
你是否只是從「一定要嚴格」換成「一定要完全信任」？還有哪些不必絕對化的選擇？|Have you replaced a rule of always being strict with a rule of always trusting completely, and what less absolute choices exist?|控制,信任'''
PARENTS['D']+='''
如果有一句要求已經不需要繼續存在，你能否先放下它，而不急著補上一條新規則？|Could you release a demand that no longer serves you without immediately replacing it with another rule?|改變,放下
如何保留支持孩子的心意，同時承認自己無法決定他人生的全部結果？|How could you keep your intention to support your child while acknowledging you cannot determine every outcome of their life?|價值觀,控制'''
PARENTS['E2']+='''
這個為孩子安排的幫助，是否符合他目前的能力、負荷與需要？你可以如何確認？|Does the help you have arranged fit your child's current capacity and needs, and how could you check?|家庭,同理心
比起再增加一個要求，你可以先減少哪個不必要的干預，讓孩子練習自主？|Which unnecessary intervention could you reduce to let your child practice autonomy before adding another demand?|控制,自主'''
