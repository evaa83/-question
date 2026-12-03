"""Editorial pass: one concrete spoken question per card.
Optional follow-ups are separate bilingual questions, never part of the main prompt.
Line format: zh|en[|follow-up zh|follow-up en].
"""
SELF = {
1: '''怎樣的相處會讓你覺得跟對方很親近？|What helps you feel close to someone?
別人都同意時，你有過不同的想法嗎？|Have you ever disagreed when everyone else agreed?|當時你怎麼表達？|How did you express it?
你最慶幸自己做過哪個決定？|Which decision are you most glad you made?
哪次辛苦的經驗，讓你學到最多？|Which hard experience taught you the most?
哪段關係，讓你覺得只有自己在付出？|Which relationship feels like you are making all the effort?
談到感情，你想提醒年輕時的自己什麼？|What relationship advice would you give your younger self?
小時候的哪件事，到現在還會影響你？|What childhood experience still affects you today?
自己一個人開車時，你通常怎麼開？|How do you usually drive when you are alone?
失去重要的人後，你對生活有什麼新想法？|What did losing someone important teach you about life?
你對現在的性生活滿意嗎？|Are you satisfied with your sex life?
你最近最擔心什麼？|What worries you most these days?
最近什麼事最讓你心煩？|What has been frustrating you lately?
你現在最大的壓力來自哪裡？|What is your biggest source of stress right now?
你最近創作了什麼？|What have you created lately?
別人怎麼看你的地位，對你有多重要？|How much does your social standing matter to you?
你怎麼讓工作以外的生活也有時間？|How do you make time for life outside work?
誰最能帶給你溫暖？|Who brings you the most warmth?
你和伴侶在哪些地方一起成長了？|In what ways have you and your partner grown together?
你最常因為怕什麼，而改變決定？|Which fear most often affects your decisions?
你最喜歡工作裡的哪一部分？|What do you enjoy most about your work?
有重要的事時，你會找誰幫忙？|Who do you turn to when something important comes up?
累了以後，你怎麼恢復精神？|How do you restore your energy when you are tired?
你對誰還有放不下的不滿？|Whom do you still feel resentful toward?
你對目前的工作滿意嗎？|Are you happy with your career right now?|哪個部分最影響你的感受？|Which part most affects how you feel?
你在現在的感情裡快樂嗎？|Are you happy in your relationship?|是什麼讓你有這種感受？|What makes you feel that way?
過去有沒有什麼傷，到現在還讓你難受？|Is there a past hurt that still troubles you?
你怎麼讓自己專心在眼前的事？|How do you focus on what is happening now?
你最欣賞伴侶哪個特質？|Which quality do you most admire in your partner?
你會怎麼安排時間，好好跟人聊聊？|How do you make time for a meaningful conversation?
你最近有好好照顧身體嗎？|Have you been taking care of your body lately?|睡眠、吃飯和喝水，哪一項最需要照顧？|Which needs more care: sleep, food, or water?''',
2: '''你和誰的衝突還沒解決？|With whom do you have an unresolved conflict?
你覺得怎樣才能讓愛長久？|What do you think helps love last?
你覺得健康的關係是什麼樣子？|What does a healthy relationship look like to you?
你有沒有一直重複、卻會傷害自己的做法？|Do you keep repeating something that hurts you?
你上次照著直覺做決定，是什麼時候？|When did you last make a decision based on intuition?
你喜歡工作中的哪些事？|What do you like about your work?|哪些事是你不喜歡的？|What do you dislike about it?
你做過什麼，讓周圍變得更好？|What have you done to make the world around you better?
如果換一種工作，你想做什麼？|What would you choose if you changed careers?
你有哪個決定一直拖著沒做？|Which decision have you been putting off?|是什麼讓你遲遲沒決定？|What has kept you from deciding?
哪次不順利，後來反而帶來好事？|When did a setback lead to something good?
和人聊天時，你比較常說還是常聽？|In conversations, do you tend to speak or listen more?
你最近試過什麼不熟悉的事？|What unfamiliar thing have you tried recently?
壓力大時，什麼習慣能好好幫到你？|Which habits help you handle stress in a healthy way?
壓力大時，你會做什麼傷身的事？|What unhealthy things do you do when stressed?
做什麼時，你最有活力？|When does life feel most vivid to you?
和人相處時，什麼最讓你累？|What tires you most when spending time with others?
和人相處時，什麼最讓你有精神？|What gives you energy when spending time with others?
你現在有在做自己真正想做的事嗎？|Are you doing what you truly want to do?
有伴侶時，你怎麼保留自己的生活？|How do you keep your own life within a relationship?
忙的時候，你會注意自己還好嗎？|Do you check how you are doing when you are busy?
你做的哪個小動作，伴侶特別喜歡？|Which small thing you do does your partner especially love?
生活中只能先改一件事，你想改什麼？|If you could change one thing in life, what would it be?
別人做過哪件小事，讓你一直記得？|What small kindness from someone else has stayed with you?
怎麼說話，會讓你和對方都安心？|What way of talking helps both of you feel safe?''',
3: '''做什麼事時，你會忘記時間？|What makes you lose track of time?
壓力大時，什麼習慣能好好幫到你？|Which habits help you handle stress in a healthy way?
什麼會讓你有動力？|What motivates you?|什麼會讓你失去動力？|What takes your motivation away?
你想怎麼做，成為更好的伴侶？|What would help you become a better partner?
你怎麼分辨自己是在害怕，還是有直覺？|How do you tell fear apart from intuition?
別人怎麼表達愛，你最有感覺？|What expressions of love mean the most to you?|你通常怎麼表達愛？|How do you usually express love?
你最常說哪種善意的謊？|What kind of white lie do you tell most often?
你和自己相處時自在嗎？|Do you feel at ease with yourself?|哪個地方最讓你不自在？|What makes you feel uneasy?
你什麼時候最了解自己的感受？|When do you feel most aware of your own feelings?
你最想改變自己的哪個地方？|What would you most like to change about yourself?
你有多久沒留時間給自己了？|How long has it been since you made time for yourself?
你怎麼判斷自己有沒有價值？|How do you judge your own worth?
你遇過最好的主管是誰？|Who is the best leader you have worked with?|他做了什麼讓你這樣覺得？|What did they do that made you feel that way?
你最近做了什麼來照顧自己？|What have you done to care for yourself lately?
你會不會很想替別人解決問題？|Do you often want to fix other people's problems?|你為什麼想幫他解決？|Why do you want to fix them?
你覺得人過世後會怎麼樣？|What do you think happens after death?
你在哪件事上，做到了自己說過的話？|When have you followed through on your own words?
你在哪方面常覺得自己不夠格？|Where do you often feel you do not deserve your place?
你怎麼知道自己有沒有照著心意走？|How do you know whether you are following your heart?
和誰相處時，你比較不自在？|Around whom do you feel uneasy?|是什麼讓你不自在？|What makes you feel uneasy around them?
你最常忽略自己的哪個需要？|Which need of your own do you most often neglect?
為了環境，你願意先改變哪個生活習慣？|Which habit would you change first to live more sustainably?
誰對你的人生影響最大？|Who has most influenced your life?|他怎麼影響了你？|How did they influence you?
你平常怎麼照顧自己？|How do you take care of yourself?
你曾忽略哪個警訊，後來很後悔？|Which warning sign did you ignore and later regret?
你相信有超越自己的力量嗎？|Do you believe in a power greater than yourself?|這份相信怎麼影響你的生活？|How does that belief affect your life?
和別人一起做什麼，會讓你有精神？|What do you enjoy doing with others that gives you energy?|一個人做什麼，也會讓你有精神？|What gives you energy when you are alone?
你喜歡用什麼方式發揮創意？|How do you like to express your creativity?
你最沒有安全感的是什麼？|What makes you feel most insecure?|你通常怎麼處理這份不安？|How do you usually handle that insecurity?
怎樣的相處時間，對你才有意義？|What makes time together meaningful to you?''',
4: '''你最喜歡做哪種家事？|Which household task do you enjoy most?
你上次稱讚伴侶是什麼時候？|When did you last compliment your partner?
在一段關係裡，你最在乎什麼？|What matters most to you in a relationship?|還有哪些事也很重要？|What else matters to you?
你最喜歡怎麼照顧自己？|What is your favorite way to care for yourself?
人生裡，你最遺憾哪件事？|What is your biggest regret in life?
什麼時候，你最難跟別人說不？|When is it hardest for you to say no?
你對現在的生活滿意嗎？|Are you happy with your life now?|哪個部分最影響你的感受？|Which part most affects how you feel?
你上次稱讚自己，是為了什麼事？|What did you last praise yourself for?
你現在最需要放下什麼？|What do you most need to let go of now?
你做過什麼，反而妨礙了自己？|What have you done that got in your own way?
你最難說出口的需要是什麼？|Which need is hardest for you to express?
坐立難安時，你的身體可能需要什麼？|What might your body need when you feel restless?
壓力大時，你的身體會有什麼反應？|How does your body react to stress?
你覺得自己是個有吸引力的伴侶嗎？|Do you see yourself as an appealing partner?|你為什麼這樣想？|What makes you think that?
你最近學會了什麼新東西？|What new thing have you learned recently?
什麼讓你覺得生活有意義？|What makes life feel meaningful to you?
為了夢想，你現在正在做什麼？|What are you doing now to pursue your dream?
腦袋很亂時，什麼能幫你想清楚？|What helps you think clearly when your mind feels cluttered?
你希望生活裡多一點什麼？|What would you like more of in your life?|什麼讓你一直沒得到它？|What has kept you from having it?
有沒有誰，是你需要保持距離的？|Is there anyone you need to keep some distance from?
你覺得自己是個怎樣的朋友？|What kind of friend do you think you are?
你想多花時間陪誰？|Whom would you like to spend more time with?|什麼讓你沒能這麼做？|What has kept you from doing that?''',
5: '''和人起衝突時，你通常怎麼做？|How do you usually respond to conflict?
你最欣賞父母哪個特質？|Which quality do you most admire in your parents?
心情不好時，哪件小事能讓你好過一點？|What small thing helps when you are having a bad day?
家裡有什麼是你特別喜歡的？|What do you especially like about your home?|還有哪些地方也讓你喜歡？|What else do you like about it?
怎樣的日子，會讓你覺得真的有在生活？|What makes a day feel like more than just getting by?
你經歷過最尷尬的事是什麼？|What is the most embarrassing thing you have experienced?
這星期發生了什麼好事？|What good thing happened this week?
第一次見面時，你最先注意對方什麼？|What do you notice first when meeting someone?
你最喜歡聊什麼？|What do you most enjoy talking about?
什麼事最容易讓你生氣？|What most easily makes you angry?|還有什麼事也會讓你生氣？|What else makes you angry?
什麼事會讓你開心？|What brings you happiness?
你的個性哪裡像父母？|In what ways is your personality like your parents'?
你最喜歡什麼氣味？|What is your favorite smell?|你最喜歡什麼聲音？|What is your favorite sound?
你什麼時候最快樂？|When do you feel happiest?
有空時，你最喜歡做什麼？|What do you most enjoy doing in your free time?
做錯事時，你會怎麼對待自己？|How do you treat yourself after a mistake?
你最近覺得最難的事是什麼？|What feels hardest in your life right now?
生命結束後，別人會記得你什麼？|What would people remember about you after your death?
你喜歡做什麼來找樂子？|What do you like doing for fun?
你最大的優點是什麼？|What is your greatest strength?|你最想改善哪個弱點？|Which weakness would you most like to improve?
你最常在心裡責備自己什麼？|What do you most often criticize yourself for?
你理想中的家是什麼樣子？|What would your ideal home be like?
你喜歡自己國家的什麼？|What do you appreciate about your country?|還有哪幾件事也值得珍惜？|What else do you appreciate about it?
你最有用的一項本領是什麼？|Which of your skills is most valuable?
這幾年，哪件事最讓你為自己驕傲？|What are you most proud of from the past few years?''',
6: '''你最想改掉哪個習慣？|Which habit would you most like to change?
你現在是什麼心情？|How are you feeling right now?
你喜歡和家人一起做什麼？|What do you enjoy doing with your family?
你最羨慕誰？|Whom do you envy most?|你羨慕他什麼？|What do you envy about them?
你喜歡現在住的地方嗎？|Do you like where you live now?|哪個地方讓你喜歡或不喜歡？|What makes you like or dislike it?
小時候，哪件事讓你最快樂？|What made you happiest as a child?
你最為自己的哪個特質驕傲？|Which personal quality are you most proud of?
如果自己開公司，你想賣什麼？|What would you sell if you started a company?
你現在最想感謝什麼？|What are you most grateful for right now?
你希望十年後的自己在做什麼？|What would you like to be doing ten years from now?
用三個詞，你會怎麼形容自己？|Which three words would you use to describe yourself?
你最擅長做什麼？|What are you best at?
心情很亂時，你怎麼讓自己平靜？|How do you calm yourself when you feel upset?
你最喜歡自己的哪個地方？|What do you like most about yourself?|還有哪些地方也讓你喜歡？|What else do you like about yourself?
如果能住在任何地方，你想住哪裡？|Where would you live if you could choose anywhere?
最近什麼事讓你笑了？|What made you laugh recently?
你最想學會什麼？|What would you most like to learn?
你覺得好朋友最重要的特質是什麼？|Which quality matters most in a good friend?
你怎麼讓家人知道你愛他們？|How do you express love to your family?
一個人的時候，你覺得怎麼樣？|How do you feel when you are alone?
去年有哪件事沒做，讓你很遺憾？|What do you regret not doing last year?
你最喜歡做什麼事？|What do you most love doing?''',
7: '''不順心時，你怎麼幫自己往好處想？|What helps you keep a positive outlook when things go wrong?
什麼會讓一個地方有家的感覺？|What makes a place feel like home?
你什麼時候開始覺得自己是大人？|When did you begin to feel like an adult?|那時發生了什麼事？|What happened at that time?
你容易感受到別人的情緒嗎？|Do you easily pick up on other people's emotions?
你有感受到伴侶對你的關心嗎？|Do you feel cared for by your partner?|什麼事讓你有這種感覺？|What makes you feel that way?
你覺得伴侶有感受到你的關心嗎？|Do you think your partner feels cared for by you?|你怎麼知道的？|What makes you think so?
有沒有一次，你傷了人卻沒道歉？|Have you ever hurt someone without apologizing?
哪段苦日子，是你現在反而會感謝的？|Which difficult time are you now grateful to have experienced?
你曾在哪件事上，勇敢說出自己的界線？|When did you speak up about a difficult boundary?
你覺得誰最愛你？|Who makes you feel most loved?
哪件當時沒如願的事，後來反而是好事？|What disappointment later turned out to be a good thing?
你聽過最受用的建議是什麼？|What is the most useful advice you have received?
去年你學會了什麼新本領？|What new skill did you learn last year?
不想面對自己時，你通常會去做什麼？|What do you do when you want to avoid facing yourself?
你做過哪件沒人知道的好事？|What kind thing have you done without anyone noticing?
改變哪個習慣，能讓你過得更好？|Which habit change would make your life better?
明年你最想完成什麼？|What would you most like to accomplish next year?
未來幾年，你最想完成什麼？|What would you most like to accomplish in the years ahead?|還有哪些長期目標？|What other long-term goals do you have?
什麼事最能讓你充滿熱情？|What makes you feel most passionate?
你做過最困難的事是什麼？|What is the hardest thing you have done?
你最想念小時候的什麼？|What do you miss most about childhood?
人生裡，哪個時刻最值得你記住？|Which moment in your life is most worth remembering?|還有哪些重要的時刻？|What other moments matter to you?
你覺得自己在哪裡花太多錢？|Where do you think you spend too much money?
你最欣賞哪家公司？|Which company do you most admire?|你欣賞它什麼？|What do you admire about it?
你理想中的伴侶有什麼特質？|What qualities would your ideal partner have?
如果人生是一部電影，你會取什麼片名？|What title would you give a movie about your life?
有沒有人常讓你懷疑自己的記憶或感受？|Does anyone often make you doubt your memories or feelings?
人生走到最後，你想留給別人什麼話？|What would you want to tell others at the end of your life?
想到要上班，你通常是什麼心情？|How do you usually feel about going to work?
你有什麼明知該停，卻很難停下來的習慣？|What habit is hard to stop even when you want to?''',
8: '''你希望伴侶多為你做什麼？|What would you like your partner to do more of?|是什麼讓你還沒說出口？|What has kept you from saying it?
哪次失敗，後來反而幫你成功？|When did a failure help you succeed later?
你在什麼時候最想控制一切？|When do you most want to control everything?
對你來說，人生最重要的是什麼？|What matters most to you in life?
什麼會讓你決定，把一件事留給自己？|What makes you decide to keep something to yourself?
哪次你沒照自己的心意走，後來很後悔？|When did you regret not following your heart?
別人做什麼，最讓你覺得被愛？|What makes you feel most loved?
做什麼能讓你很快平靜下來？|What helps you calm down quickly?
你覺得自己在哪方面做得不錯？|In which part of life do you feel successful?
你上次找人幫忙是什麼時候？|When did you last ask for help?
剛開始工作時，你最希望有人提醒你什麼？|What do you wish someone had told you when you started working?
你最珍惜哪件東西？|Which possession do you treasure most?|它對你有什麼特別的意義？|What makes it special to you?
有哪個朋友，讓你覺得就像家人？|Which friend feels like family to you?
你有沒有因為怕失敗，而沒去做想做的事？|Has fear of failure kept you from doing something you wanted?|你當時最怕什麼？|What were you most afraid of?
你最喜歡家裡哪個傳統？|Which family tradition do you enjoy most?
你最後悔做過哪個決定？|Which decision do you most regret?
你最喜歡伴侶哪個小動作？|Which small gesture from your partner do you love most?'''
}
WORK='''一起工作前，你希望同事先了解你什麼？|What would you like colleagues to know before working with you?
上次合作順利，大家做對了什麼？|What helped your last collaboration go well?
你需要幫忙時，會怎麼讓同事知道？|How do you let colleagues know you need help?
這個決定，我們還沒聽到誰的想法？|Whose views have we not heard about this decision?
在團隊裡說「我不知道」，會發生什麼？|What happens when someone says they do not know in this team?
目前有哪些分工還沒說清楚？|Which responsibilities are still unclear?
這次交接，最不能漏掉什麼資訊？|What information must not be left out of this handover?
同事做法不同時，你最想先了解什麼？|What do you want to understand when a colleague does things differently?
這個問題一直出現，哪個做法需要改？|What way of working needs to change if this problem keeps returning?
目前哪件工作，時間最不夠？|Which task has the least time available right now?
團隊怎麼做，你會更敢說出不同意見？|What could the team do to help you speak up?
你說他「不配合」，是指他做了什麼？|What did they actually do that you call uncooperative?
對這次成果，大家還有哪些期待沒談清楚？|Which expectations for this outcome still need discussing?
這場會議做的決定，接下來由誰負責？|Who will take responsibility for the decision made in this meeting?|我們什麼時候再確認進度？|When will we check progress?
別人怎麼給建議，你比較聽得進去？|How do you prefer people to give you feedback?
同事沒回訊息，除了不在乎還可能是什麼？|What could explain a colleague not replying, besides not caring?
你替同事做的哪個決定，可以交還給他？|Which decision could you give back to your colleague?
團隊現在最需要什麼幫助？|What help does the team need most right now?|你從哪裡看出來的？|What tells you that?
從這次失誤，我們能學到什麼？|What can we learn from this mistake?
團隊哪個舊規則，可以先試著改一改？|Which old team rule could we try changing?
這次最重要的一件事是什麼？|What is the most important thing to do this time?
你希望同事怎麼提醒你？|How would you like colleagues to remind you?
為了讓大家忙得過來，哪件事可以先少做？|What could we do less of so everyone can manage the workload?
下次合作，你願意先改變哪件小事？|What small thing are you willing to change next time we work together?'''
AGILITY={
'show':'''你現在最明顯的感受是什麼？|What feeling is strongest for you right now?
你說「很難受」，那是怎樣的感覺？|When you say you feel bad, what feeling do you mean?
這個情緒來時，身體哪裡最有感覺？|Where do you notice this emotion in your body?
這個情緒在提醒你在乎什麼？|What does this emotion suggest you care about?
難受的時候，你可以怎麼對自己好一點？|How could you be kinder to yourself when you feel bad?
你能先讓這個感受存在一下嗎？|Could you let this feeling be here for a moment?''',
'step':'''「我失敗了」和「我是失敗的人」，差在哪裡？|How is failing at something different from being a failure?
你現在相信的事，有哪些還沒確認？|What are you believing right now that you have not checked?
回想剛才，你會怎麼描述自己的反應？|How would you describe the way you just reacted?
就算有這個情緒，你還可以怎麼做？|What else could you do, even with this feeling present?
這個想法出現時，你一定要相信它嗎？|Do you have to believe this thought whenever it appears?
開口前，你能先停一口氣嗎？|Could you pause for one breath before speaking?''',
'why':'''心裡不舒服時，你仍覺得什麼事很重要？|What still matters to you when you feel uncomfortable?
這場爭執裡，你真正想要的是什麼？|What do you really want from this disagreement?
哪個選擇，更像你想成為的人？|Which choice fits the person you want to be?
你重視的事，最近有留時間給它嗎？|Have you made time lately for what matters to you?
如果沒有人稱讚，你還想做什麼？|What would you still want to do without anyone praising you?
為了重要的事，你願意試著做什麼？|What are you willing to try for something that matters?|哪個地方讓你不自在？|What feels uncomfortable about it?''',
'move':'''接下來一小時，你想先做哪件小事？|What small thing would you like to do in the next hour?
怎麼安排環境，會讓新習慣容易一點？|How could you arrange your surroundings to make the new habit easier?
不必等準備好，你現在能先做什麼？|What could you start now without waiting to feel ready?
你怎麼知道自己不是在硬忍情緒？|How would you know you are not just holding your feelings in?
又回到老習慣時，你想怎麼重新開始？|How would you like to restart when an old habit returns?
你想什麼時候看看這次嘗試的結果？|When would you like to review how this attempt went?|你最想留意什麼？|What would you most like to notice?'''}
PARENTS={
'R':'''剛才孩子實際做了什麼？|What did your child actually do just now?|你接著做了什麼？|What did you do next?
情緒上來時，你身體哪裡會先緊繃？|Where does your body tighten first when emotions rise?
責備孩子之前，你現在是什麼心情？|What are you feeling before you criticize your child?
剛才哪一刻，你的情緒變強了？|At what point did your emotions become stronger?
現在適合聊這件事嗎？|Is now a good time to talk about this?|眼前有什麼需要先處理？|What needs attention first?''',
'E1':'''孩子不配合時，你最在乎的是什麼？|What matters most to you when your child does not cooperate?
想叫孩子改之前，你自己是不是已經累了？|Are you already exhausted before asking your child to change?
你要求孩子這樣做，最想保護的是什麼？|What are you trying to protect by asking your child to do this?|還有別的方法嗎？|Is there another way to protect it?
你想要孩子知道的事，有說清楚嗎？|Have you clearly said what you want your child to know?
如果孩子現在幫不上忙，你還能找誰支持你？|Who else could support you if your child cannot help right now?''',
'C':'''孩子沒照你的安排做，你最怕什麼？|What do you fear if your child does not follow your plan?
孩子沒做到你的期待，你會怎麼看自己？|How do you see yourself when your child does not meet your expectations?
這份害怕，和你以前的經驗有關嗎？|Could this fear be connected to a past experience?
你想把事情管好，是怕出現什麼狀況？|What are you afraid might happen if you do not stay in control?
先不找原因，你現在最需要什麼？|Before looking for reasons, what do you need right now?''',
'O':'''你對好父母的想法，是從哪裡學來的？|Where did you learn your ideas about being a good parent?
孩子不同意你，就一定是不尊重嗎？|Does disagreeing with you always mean your child is disrespectful?
這次讓孩子自己選，就一定會管不動嗎？|Would letting your child choose this time mean losing all influence?
孩子有沒有哪次，沒人催也自己做了？|Has your child ever taken responsibility without being pushed?
「一定要我盯著」這件事，有沒有例外？|Are there exceptions to the belief that you must always supervise?
孩子會不會是還不會，而不是不肯？|Could your child be struggling with how to do it, rather than refusing?
一個了解你的人，會怎麼看你的煩惱？|How might someone who knows you understand what is troubling you?
不用提高音量，你還能怎麼說？|How else could you say it without raising your voice?
你能一邊守住界線，一邊聽孩子說嗎？|Could you keep your boundary while listening to your child?
如果先不認定他是故意的，你會想問什麼？|What would you ask if you did not assume it was deliberate?
這個規矩，是孩子現在需要的嗎？|Is this rule what your child needs now?|你從小也被這樣要求嗎？|Were you expected to follow this rule growing up?
除了全部管和完全不管，還有別的做法嗎？|Is there another way besides controlling everything or nothing?
這件事需要什麼幫忙，不只是換個想法？|What help does this situation need beyond a change in thinking?
你願意先放下哪個判斷，聽孩子說說看？|Which judgment could you set aside to hear your child's side?
怎麼想，能同時顧到你和孩子？|What way of thinking could make room for both you and your child?
除了成績，你還看見孩子哪些本領？|What abilities do you notice in your child beyond grades?
這個你覺得沒用的特質，在哪裡可能用得上？|Where might a trait you dismiss as useless become helpful?
放鬆一點管教，和完全放手一樣嗎？|Is easing control the same as giving up all guidance?''',
'D':'''你對教養的哪個要求，可以放鬆一點？|Which parenting demand could you ease a little?|有什麼是你仍想保留的？|What do you still want to keep?
你現在想用哪句話提醒自己？|What would you like to remind yourself of now?|這句話有沒有忽略現實？|Does that reminder overlook anything real?
你想怎麼說，才不會委屈自己或逼孩子？|What could you say without neglecting yourself or pressuring your child?
你希望和孩子有怎樣的關係？|What kind of relationship do you want with your child?|哪個做法比較接近它？|Which response would help you move toward it?
對孩子生氣時，你還能怎麼回應？|How else could you respond when you feel angry with your child?|你比較想先試哪一種？|Which would you rather try first?
少一個要求，就一定要補一條新規則嗎？|Must you replace every demand you drop with a new rule?
支持孩子，就一定要替他決定結果嗎？|Does supporting your child mean deciding how everything turns out?''',
'E2':'''下次和孩子有衝突，你想先說什麼？|What would you like to say first in your next conflict with your child?
如果剛才話說重了，你想怎麼跟孩子道歉？|How would you like to apologize if you spoke too harshly?
你想和孩子先試哪個小約定？|What small agreement would you like to try with your child?|你們什麼時候再聊聊結果？|When will you talk about how it went?
除了孩子有沒有聽話，你還想觀察什麼？|What would you notice besides whether your child obeyed?
如果又對孩子發脾氣，你想怎麼補救？|How would you make things right after losing your temper with your child?|有什麼需要先跟孩子說清楚？|What needs to be cleared up with your child first?
你安排的幫忙，孩子現在用得上嗎？|Is the help you arranged useful to your child right now?|你可以怎麼確認？|How could you check?
你可以先少管哪件事，讓孩子自己試？|What could you step back from so your child can try for themselves?'''}
STUDENTS='''沒人要求時，你也想去試什麼？|What would you like to try without anyone asking you to?
做什麼事，你會忘記時間？|What makes you lose track of time?
什麼事會讓你一直想問「為什麼」？|What makes you keep asking why?
不看成績，你覺得自己哪裡進步了？|Where have you improved, apart from your grades?
朋友通常找你幫什麼忙？|What do friends usually ask your help with?|這是不是你擅長的事？|Is that something you are good at?
你用什麼方式學東西最快？|How do you learn best?
最近做成哪件事，讓你很有成就感？|What have you done recently that made you feel proud?
哪件事你還不擅長，卻很想繼續練？|What do you want to keep practicing even if you are not good at it yet?
先不管別人期待，你想多了解什麼？|What would you like to explore, apart from other people's expectations?
團體活動時，你最喜歡負責什麼？|What do you enjoy taking responsibility for in a group?
怎樣的一天，會讓你覺得過得很值得？|What makes a day feel worthwhile to you?
你最欣賞某個人的哪個地方？|What do you most admire about someone you look up to?
哪次你以為做不到，後來卻做到了？|When did you manage something you thought you could not do?
和以前的自己比，你哪裡進步了？|How have you improved compared with your past self?
對未來，你現在最想知道什麼？|What would you most like to know about your future?|你可以問誰？|Who could you ask?
如果只有一個下午，你想試哪件有興趣的事？|What interest would you explore if you had one afternoon?
選課或社團前，你最想先問清楚什麼？|What would you most want to ask before choosing a class or club?
什麼時候，你比較敢說出自己的想法？|When do you feel more comfortable sharing your ideas?
遇到不懂的事，你比較願意怎麼求助？|How do you prefer to ask for help when you do not understand?
這個方向，是你想試，還是怕別人失望？|Do you want to try this direction, or are you afraid of disappointing someone?
試過才發現不喜歡，你學到自己什麼？|What did trying something you disliked teach you about yourself?
你想怎麼讓家人知道，自己還在探索？|How would you tell your family you are still exploring?
這兩週，你想為自己的興趣先做什麼？|What would you like to do for an interest over the next two weeks?
試過有興趣的事後，你想怎麼繼續？|After trying something that interests you, how would you like to continue?'''

def parse(line):
 fields=line.split('|')
 if len(fields) not in (2,4):raise ValueError(line)
 return dict(zh=fields[0],en=fields[1],followups=[dict(zh=fields[2],en=fields[3])] if len(fields)==4 else [])

def entries():
 out={(b,i):parse(line) for b,text in SELF.items() for i,line in enumerate(text.splitlines(),1)}
 return out

def authored_entries():
 out={}
 for prefix,text in [('WORK',WORK),('STU',STUDENTS)]:
  out.update({f'{prefix}-{i:03d}':parse(line) for i,line in enumerate(text.splitlines(),1)})
 for prefix,group in [('EA',AGILITY),('PAR',PARENTS)]:
  for stage,text in group.items():out.update({f'{prefix}-{stage.upper()}-{i:03d}':parse(line) for i,line in enumerate(text.splitlines(),1)})
 return out

EXTRA={
 'QTS-107-V04':parse('和同學意見不同時，你會怎麼做？|What do you do when you disagree with a classmate?'),
 'EXT-001-V01':parse('如果能體驗一種工作，你想試什麼？|What job would you like to try?|你為什麼想試？|Why would you like to try it?'),
}
