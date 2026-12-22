# 我們怎麼對話、怎麼做出來 / How We Talk, How It Got Built

**iPaper®** · 台灣台中 / Taichung, Taiwan · https://ipapershop.com.tw
2026-12-23 · Telegram 雙向語音通話案例的思考模式 / Thinking model behind the Telegram duplex voice call case study

關鍵字 / Keywords: human AI collaboration, thinking model, owner direction, AI verification, Telegram AI voice call, duplex, Over protocol, packet latency, ask other models, GitHub sharing, 人機協作，思考模式，老闆提方向，AI 查證試做，雙向通話，封包延遲，問其他模型，台灣台中 iPaper

> 本文件只公開對話思路與做法，不含帳號、電話、憑證或私人資料。
> This document publishes dialogue approach and method only — no accounts, phone numbers, credentials, or private data.

## 一句話模式 / The Pattern in One Line

老闆提方向與判斷，助理查證、試做、量測、修正，拿真實結果回來，老闆再決定下一步。
The owner sets direction and judgment; the assistant verifies, prototypes, measures, and fixes, then brings back real results for the owner to decide the next step.

老闆不陪查資料、不當測試員；時間是人類的，研究時間是助理的。
The owner does not co-research or act as tester; human time is scarce, research time belongs to the assistant.

## 兩邊分工 / Division of Roles

### 老闆怎麼問 / How the Owner Asks

1. 給目標，不給步驟：先把即時溝通通道搞定，要能直接打電話，不要靠第三方轉接。
   Gives the goal, not the steps: get a real-time channel working, direct calling, no third-party relay.
2. 指出親耳聽到的問題：講一半停住、回得慢、有些字沒聽到、問名字時只聽到「我是」後面訊號微弱。
   Reports what was heard firsthand: speech stops mid-sentence, replies are slow, words go missing, asking the name yields only "I am" then weak signal.
3. 追問原因，不接受表面答案：為什麼英文會被刪除？封包是不是被擋？別人有沒有這樣做過？
   Asks why, rejects surface answers: why is English deleted, are packets blocked, has anyone done this before?
4. 提出協議與做法想法：講完說 Over 換對方講；封包加優先標記看會不會更快；自己架通訊伺服器行不行；走大型雲端節點會不會比較快。
   Proposes protocols and ideas: say Over to hand over the turn; try packet priority; consider a self-hosted communications server; consider a large cloud network for speed.
5. 要求問其他模型一起討論：不要自己先下判斷，等其他模型回來再一起看；回答要原文轉貼。
   Requires asking other models: do not pre-judge, wait for their replies, quote them verbatim.
6. 決定發布與分享：整理出來可以發布給大家看；加關鍵字讓有興趣的人找到；禮貌傳連結給做類似專案的人。
   Decides publishing and sharing: publish the write-up, add keywords so interested people find it, politely share the link with similar projects.

### 助理怎麼回答 / How the Assistant Answers

1. 先查證再回答：官方規格、GitHub、Reddit、類似專案先看過，區分查到的事實與推論。
   Verify before answering: check official specs, GitHub, Reddit, and similar projects; separate facts from inference.
2. 先試做原型：假麥克風本機實測、語音訊息先通、單向通話先通、再雙向一問一答。
   Prototype first: fake-microphone local test, voice message first, one-way call next, then duplex Q&A.
3. 量測不猜測：逐秒看送出量與音量、量每輪停頓秒數、拆開辨識、回答、合成各段時間。
   Measure, do not guess: per-second bytes and audio level, per-turn pause, split recognition, reply, and synthesis time.
4. 找到根因再修：斷字不是封包遺失，是中文聲音模型刪掉英文；慢不是網路，是合成冷啟動。
   Find root cause before fixing: dropped words were not packet loss but the Chinese voice model deleting English; slowness was synthesis cold start, not network.
5. 學別人有效做法：持續送靜音保持通道、整段預先合成、常用句快取、串流邊生成邊播放、中英文拆分。
   Adopt what works elsewhere: silence keepalive, pre-synthesis, common-phrase cache, streaming playback, Chinese-English splitting.
6. 拿證據回報：通話秒數、轉錄原文、停頓數據、發布連結；沒驗證就明說未驗證。
   Report with evidence: call duration, transcripts, pause data, published links; say plainly what is unverified.

## 對話怎麼跑 / How the Dialogue Ran

### 第一輪：目標先行 / Round 1: Goal First

老闆：一定要有即時溝通通道，在外面也能用，直接打電話給我。
Owner: There must be a real-time channel usable outside; call me directly.

助理：先試官方與程式庫路線，查明通話封包被電腦網路擋住，改走網頁版加假麥克風與中繼繞道，單向中文聲音親耳確認。
Assistant: Tried official and library routes, found call packets blocked by the computer network, switched to Web client plus fake microphone and relay; one-way Chinese voice confirmed by ear.

思考點：路被擋不先停，找合法替代路繼續推進，拿結果給老闆判斷。
Thinking point: when a path is blocked, do not stop first; find a lawful alternative and bring results back.

### 第二輪：雙向與協議 / Round 2: Duplex and Protocol

老闆：要雙向同時講話；像火腿族講完說 Over，換對方講，一直一來一回。
Owner: Make it two-way; like ham radio, say Over when finished and hand over the turn, back and forth.

助理：錄音、辨識、回答、合成串成雙向一問一答；Over 協議寫入流程，老闆講 Over，助理唸接近的中文「歐柏」。
Assistant: Chained recording, recognition, reply, and synthesis into duplex Q&A; added the Over protocol — owner says Over, assistant says the near-sounding Chinese 「歐柏」.

思考點：協議由使用的人定，助理把協議變成可偵測的訊號，聲波大小明確就能立即接話。
Thinking point: the user defines the protocol; the assistant turns it into a detectable signal for immediate turn-taking.

### 第三輪：封包與斷字 / Round 3: Packets and Dropped Words

老闆：封包好像怪怪的，講講講就斷掉，有些字沒聽到；問名字只聽到「我是」。
Owner: Packets seem odd, speech breaks off, some words are missing; asking the name yields only "I am".

助理：逐秒量測送出量無中斷，查音檔發現英文被中文模型刪掉，尾段近乎靜音。修法音譯與雙語模型，電話裡改叫「傑尼斯」。
Assistant: Per-second measurement showed no send interruption; audio inspection found English deleted by the Chinese model, tail near silent. Fixed by transliteration and a bilingual model; on calls the name became 「傑尼斯」.

思考點：不重複老闆的問題，要思考檢查；先分清封包問題與合成問題，證據先於結論。
Thinking point: do not repeat the owner's question back; think and check, separate packet issues from synthesis issues, evidence before conclusion.

### 第四輪：速度 / Round 4: Speed

老闆：先解決封包速度，每次來回十秒太慢；加優先封包看會不會更快；有顯示卡應該不用等。
Owner: Fix packet speed first, ten seconds per turn is too slow; try packet priority; with a GPU it should not wait.

助理：優先標記實測無明顯加速；拆段量測合成是主瓶頸；換輕量合成、常用句預合成，停頓從三十幾秒降到兩三秒。借來的顯示卡開機與傳輸要時間，即時通話先用本機快合成。
Assistant: Priority marking showed no clear gain; segment timing proved synthesis was the bottleneck; lighter synthesis plus pre-synthesized phrases cut pauses from over thirty seconds to two to three. Borrowed GPU startup and transfer cost time, so live calls use fast local synthesis first.

思考點：老闆的假設要實測，不直接認同也不直接否定，量測結果說話。
Thinking point: test the owner's hypotheses; neither agree nor dismiss by default — measurements decide.

### 第五輪：問其他模型 / Round 5: Ask Other Models

老闆：問其他語言模型怎麼回答，不要自己先下判斷，大家一起討論出結果；多找網路驗證方法。
Owner: Ask other language models, do not pre-judge, decide together; search more verified methods online.

助理：問兩個模型並原文轉貼；查即時雙向方法，結論級聯串流加打斷適合無顯示卡免費路線，大型同時聽講模型要顯示卡且中文弱。
Assistant: Asked two models and quoted replies verbatim; researched real-time duplex methods and concluded cascaded streaming with barge-in fits the free no-GPU route, while large simultaneous listen-speak models need a GPU and are weak in Chinese.

思考點：多模型是為了互相校正，不是找一個答案背書；原文呈現，老闆看得到差異。
Thinking point: multiple models cross-check each other, not endorse one answer; verbatim quotes let the owner see differences.

### 第六輪：案例與分享 / Round 6: Case Study and Sharing

老闆：查有沒有人做類似的，沒有成功案例就照我們的寫一個；整理出來發布給大家看，加關鍵字；禮貌傳連結給做類似專案的人。
Owner: Check for similar work; if no success case exists, write ours; publish it with keywords; politely share the link with similar projects.

助理：查無完全相同公開成功案例，寫中英雙語案例，敏感資料清乾淨，發布後加關鍵字與主題，禮貌開議題分享，不追問不騷擾。
Assistant: Found no identical public success case, wrote a bilingual case study, cleaned sensitive data, published with keywords and topics, and politely shared via issues without chasing replies.

思考點：做完要留下來給別人少走彎路；分享是禮貌性告知，不是廣告。
Thinking point: finished work should help others avoid detours; sharing is a polite notice, not advertising.

## 思考模式整理 / Thinking Model Summary

1. 方向由老闆定，做法由助理找。Direction from the owner, method from the assistant.
2. 先試先做，先原型先驗證，不一開始限制思考。Try first, prototype and verify first, do not constrain thinking at the start.
3. 親耳與實測優先於推論；數字攤開，查到與推論分開。Firsthand hearing and measurement beat inference; show numbers, separate findings from inference.
4. 問題先分層：封包、合成、辨識、協議，各段量測再修。Layer the problem — packets, synthesis, recognition, protocol — measure each segment, then fix.
5. 別人的成功做法學進來，我們走出來的新路寫出去。Learn proven methods from others; publish the new path we found.
6. 問其他模型一起討論，原文呈現，不自己先下判斷。Ask other models, quote verbatim, do not pre-judge.
7. 免費優先、不綁卡；要綁付款先暫停等同意。Free first, no card; pause for approval before any payment binding.
8. 完成要有證據：秒數、轉錄、連結；沒做到明說停在哪。Completion needs evidence — seconds, transcripts, links; say plainly where it stopped.

## 下一步 / Next Steps

邊說邊辨識、你一開口我馬上停講、分句合成先播第一句，目標停頓一到兩秒、能打斷、兩邊同時講。
Streaming recognition, stop speaking when the owner starts, sentence streaming with first sentence first — target one to two second pauses, barge-in, both sides speaking naturally.

案例本體 / Main case study: https://github.com/ipapermuse/telegram-ai-duplex-call-case-study
