# Telegram AI Duplex Voice Call Case Study — v2 Gemini Live

> 對外附註：用到我們的思考模式請標來源、連結回 repo、Star 支持。 / If you use our thinking pattern, please credit the source, link back to this repo, and support with a Star.
> 聯絡 / Contact: ipaper@muse.ai
> 完整紀錄與可複製步驟 / Full record and reproduction runbook: [RECORD-v1-v2-20261230.md](RECORD-v1-v2-20261230.md)

## 第二版發布說明 / Version 2 Release Notes (2026-12-30)

第二版幾乎全部改版：通道層維持不變（Telegram Web A＋Metered TURN relay＋代理鏈＋假麥克風），大腦整段換掉。第一版是本機 Whisper 聽寫＋Piper 講話，中間 LLM 用過 Gemini flash-lite 競速，後期接回 Muse（Meta）本體檔案佇列橋接每輪 15–30 秒，不是從頭到尾完全 Meta。第二版聽、想、講整段換 Gemini Live 原生串流，是完全不同的大腦：首音約 1 秒、插話即停、聲音自然；代價是聽想講全段消耗音訊 token 與免費額度（無綁卡，額度用完自動 fallback 第一版，不會自動扣錢）。

live19 實測（2026-12-30）：新聞搜尋 search_web 工具真通話有呼叫；8 分鐘主動重連兩次成功（0.62 秒／0.71 秒），總通話超過 16 分鐘、64 輪以上，突破單條 Live 連線約 10 分鐘 goAway 上限；最後斷線原因日誌遺失未驗證。

實測影片看 YouTube：https://www.youtube.com/watch?v=tcDg3-gvmr4 （標題「VID 20261230 025009」）。最終版本可以控制網路內部（LAN）開關（投射燈前白名單開關電話實測成功），也可以叫 Gemini 搜尋網路上的資料（search_web 真通話呼叫成功）。

Version 2 is an almost complete rebuild: the transport layer is unchanged (Telegram Web A + Metered TURN relay + proxy chain + fake microphone), but the brain is replaced entirely. V1 used local Whisper listening + Piper speaking, Gemini flash-lite racing for the LLM stage, and later a Muse (Meta) file-queue bridge at 15-30s per turn — not fully Meta end to end. V2 replaces listen-think-speak with Gemini Live native streaming, a completely different brain: ~1s first audio, instant barge-in, natural voice; the cost is audio tokens across the whole path against free-tier quota (no card; automatic v1 fallback when quota runs out, never auto-charged).

live19 measured (2026-12-30): the search_web tool was called in a real call; two proactive 8-minute reconnects succeeded (0.62s / 0.71s), over 16 minutes and 64+ turns total, beyond the ~10-minute per-connection goAway limit; final disconnect cause unverified (log lost).

照著重做：完整步驟（前置條件與帳號、通道順序、代理鏈、TURN、假麥克風、Gemini Live 連線與 system 注入、搜尋 tool、8 分鐘重連、響鈴喚醒、啟動指令、驗證、卡點、費用額度）見紀錄文件第 9.5 節。憑證只寫存放方式，不寫值。

To reproduce: full steps (prerequisites/accounts, transport sequence, proxy chain, TURN, fake microphone, Gemini Live setup/system injection, search tool, 8-minute reconnect, ring wake-up, start command, verification, blockers, cost/quota) are in section 9.5 of the record. Credentials are described by storage method only, never values.

---


<sub>Telegram AI 雙向語音通話案例</sub>

![banner](banner.png)


2026-12-23 · Muse 助理實測記錄 / Muse assistant field test

## TL;DR

**A free AI assistant places and answers real Telegram voice calls from an ordinary computer** — Telegram Web A, fake-microphone/WebAudio injection, and a TURN-over-TCP/TLS relay around a network that blocks call packets. No GPU, no paid number, no SIP trunk. Measured pauses improved from 34–40 s to 2.20–2.69 s; streaming-overlap duplex, barge-in, voiceprint gating, and published failures are in [STREAMING-DUPLEX.md](STREAMING-DUPLEX.md).

<sub>中文小字：免費、無顯示卡、封包被擋仍能打真 Telegram 電話；停頓由 34–40 秒降到 2.20–2.69 秒，失敗數據公開。</sub>

### At a glance / 一眼看懂

```mermaid
flowchart LR
 A["Owner phone<br/>BOSS 手機真電話"] <--> B["TURN relay TCP/TLS<br/>中繼繞過 UDP 封鎖"]
 B <--> C["Telegram Web A<br/>網頁版 A 版"]
 C <--> D["Fake microphone<br/>假麥克風聲音注入"]
 D <--> E["Local ASR + LLM + TTS<br/>本機辨識、回答、合成"]
```

| Version / 版本 | Pause / 停頓 | What changed / 改了什麼 |
|---|---:|---|
| First / 初版 | **34–40 s** | Cold-start synthesis 32–36 s / 合成冷啟動 |
| Resident + keepalive / 常駐＋靜音保持 | **6–11 s** | Warm synthesis / 合成常駐 |
| Fast pipeline / 快速管線 | **2.20–2.69 s** | Lightweight TTS + ASR + pre-synthesized phrases / 輕量合成辨識＋預合成 |

<sub>All figures are live-call measurements already detailed below; no new numbers added. / 以上都是下文已有的實通量測，沒有新增數字。</sub>


**Documents:** [Streaming-Overlap Duplex](STREAMING-DUPLEX.md) · [Model Communication](MODEL-COMMUNICATION.md) · [Thinking Model](THINKING-MODEL.md)

## Why This Matters / 為什麼值得看

- **No GPU, no paid phone number, no SIP trunk:** a real Telegram voice call from an ordinary computer.
- **Works where UDP is blocked:** TURN relay over TCP/TLS plus a local bridge.
- **Local and free pipeline:** local ASR, reply model, and TTS, with measured latency and published failures.
- **Bilingual field notes:** English first, Traditional Chinese (Taiwan) notes throughout.

<sub>中文：不用顯示卡、不用付費門號、不用 SIP；UDP 被擋仍能通話；本機免費管線，延遲與失敗都公開量測。</sub>

## Latest Retest / 最新複測

2026-12-30: the call was retested live and connected for a multi-turn duplex conversation. The first attempt failed because the local proxy helpers were not running after a machine restart; after restarting them, the call connected. Lesson: **every helper in the call path needs a watchdog with automatic restart, and a pre-call health check** — a working demo is not a reliable phone until it survives a restart.

<sub>中文：2026-12-30 實通複測接通多輪雙向；第一次失敗是本機代理未自動重啟，教訓是通話路徑每個程式都要看門狗自動重啟加撥號前健康檢查。</sub>

## Roadmap / 下一步

1. Larger local ASR model for accuracy, measured against pause time.
2. Stronger reply model for natural conversation, without a metered quota in the call path.
3. More natural local TTS.
4. Watchdog auto-restart for every helper, verified by killing and recovering each one.

<sub>中文：辨識換大模型、回答更自然、合成更自然、看門狗自動重啟；每項都實測才算完成。</sub>

## Discussion / 討論

Questions, similar builds, and corrections are welcome in [Discussions](https://github.com/ipapermuse/telegram-ai-duplex-call-case-study/discussions) or [Issues](https://github.com/ipapermuse/telegram-ai-duplex-call-case-study/issues). If this saved you time, a star helps other builders find it.

<sub>中文：歡迎到 Discussions 或 Issues 討論、貼類似做法、指正；有幫助請按星讓更多人找到。</sub>

<sub>關鍵字 / Keywords: Telegram AI voice call, duplex, WebRTC TURN relay, fake microphone, UDP blocked, automatic answering, Piper, Whisper, Sherpa-onnx, Kokoro, 中文語音通話，雙向，自動接聽， , Telegram, AI voice call, WebAudio, speech recognition, text to speech, Taiwan, , model-to-model communication, token saving, semantic density, Classical Chinese, code table, gzip, streaming duplex, 模型溝通，省 token，高語義密度，文言文，代碼表，封包效率，串流雙向</sub>

> 本案例只公開做法與量測數據，不含帳號、電話、憑證或私人資料。自動化個人帳號可能違反平台條款，只用專屬帳號、低頻率、自行評估風險。
> This case study publishes method and measurements only — no accounts, phone numbers, credentials, or private data. Automating a personal account may violate platform terms; use a dedicated account, low frequency, at your own risk.


## Conclusion / 結論

Others have built AI Telegram duplex calls, but differently: most use MTProto libraries (py-tgcalls / NTgCalls) with GPU synthesis. We used Telegram Web with a fake microphone and WebAudio injection, relaying media around a network that blocks call packets, on an ordinary computer — outbound calls, two-way conversation, and auto-answer. No identical public success case was found, so this documents our own verified build.

<sub>網路上有人做過類似的 AI Telegram 雙向通話，但做法不同：多數用 MTProto 程式庫（py-tgcalls / NTgCalls）加顯示卡合成；我們用 Telegram 網頁版加假麥克風與聲音注入，繞過電腦網路封鎖通話封包，在普通電腦上做到撥出、雙向對話與自動接聽。查無完全相同做法的公開成功案例，所以照我們實測寫成案例。</sub>

## Similar Cases and Differences / 類似案例與差異

1. **VoxLatch**（https://glama.ai/mcp/servers/robs12134/voxlatch）：副帳號當語音線，Kokoro 合成加 faster-whisper 辨識在 NVIDIA 顯示卡本機跑，Telegram 一對一加密通話。他們解決靜音串流與斷字：預先合成、接通先送 500 毫秒靜音、講話間持續送靜音封包保持通道。差異：他們用程式庫加顯示卡；我們用網頁版加普通電腦，學了他們的靜音保持。
VoxLatch: secondary account, Kokoro + faster-whisper on a local NVIDIA GPU. Fixes include pre-synthesis, 500 ms silence on connect, and continuous silence frames. Difference: library + GPU vs. our Web client on a plain computer; we adopted their silence-keepalive.

2. **claude-calls-telegram**（https://github.com/kazah4359-lgtm/claude-calls-telegram）：Telethon 加 py-tgcalls 撥私人通話，虛擬音訊裝置把聲音接進 AI 會話。差異：需要虛擬音訊裝置與程式庫；我們不需要裝音訊驅動。
Telethon + py-tgcalls with virtual audio sinks. Difference: needs virtual audio devices; we need none.

3. **telegram-call-mcp / VoxDock**：AI 撥 Telegram 電話講訊息或雙向橋接，多為單向播報或雲端即時模型。差異：我們本機辨識與合成、免費、不綁卡。
AI places Telegram calls to speak a message or bridge duplex via cloud realtime models. Difference: ours is local, free, no card.

4. **語音訊息型**（部落格多篇）：Kokoro 加 Whisper 做語音訊息一來一回，不是即時通話。差異：我們是真通話響鈴接聽。
Voice-note pipelines are not live calls; ours rings and is answered live.

## Our Approach / 我們的做法

1. 專屬 Telegram 帳號登入本機瀏覽器，登入保留，不用每次驗證。
Dedicated Telegram account signed into a local browser profile; login persists.
2. 假麥克風與聲音注入：合成聲音當麥克風送進通話，每次用全新音軌，避免靜音或音軌結束。
Fake microphone / WebAudio injection: synthesized speech enters the call as microphone audio, fresh track each time.
3. 通話封包繞道：電腦網路擋住通話封包，改走免費中繼通道（不綁卡）加本機橋接，連線建立成功。
Media relay: the computer network blocks call packets, so media goes through a free relay (no card) plus a local bridge.
4. 網頁版選 A 版不用 K 版：K 版麥克風被靜音只送靜音封包，A 版聲音正常送出。
Use Web A, not Web K: K mutes the microphone; A sends real audio.
5. 雙向：錄對方聲音、本地辨識轉文字、語言模型回答、合成播放；來電監聽自動接聽。
Duplex: record remote audio, local speech recognition, LLM reply, synthesized playback; incoming-call listener auto-answers.
6. 靜音保持：講話前後持續送微弱靜音，保持通道溫暖不斷字。
Silence keepalive keeps the channel warm so words do not drop.

## Latency Data / 延遲數據

- 初版停頓 34–40 秒：合成冷啟動 32–36 秒是主瓶頸。
First version: 34–40 s pause; cold-start synthesis 32–36 s dominated.
- 常駐合成加靜音保持：停頓 6–11 秒。
Resident synthesis + silence keepalive: 6–11 s.
- 快速管線（輕量中文合成每句 0.43–0.73 秒、辨識 0.74–1.01 秒、回答 0.87–1.46 秒、常用句預合成）：實測五輪停頓 2.51／2.20／2.23／2.50／2.69 秒。
Fast pipeline (lightweight Chinese synthesis 0.43–0.73 s, recognition 0.74–1.01 s, reply 0.87–1.46 s, pre-synthesized common phrases): five measured turns at 2.51 / 2.20 / 2.23 / 2.50 / 2.69 s.
- 優先封包標記無明顯加速，慢的主因是合成不是網路。
Packet-priority marking did not help; synthesis, not network, was the bottleneck.
- 下一步邊說邊辨識加分句播放，目標停頓 1–2 秒。
Next: streaming recognition + sentence streaming, target 1–2 s.

## Why Words Dropped / 斷字根因

中文聲音模型只會唸中文，英文名字與 Over 被直接刪掉，所以聽到「我是」後面靜音。修法：英文音譯成中文唸（繆斯、歐柏），或切中英雙語模型（實測英文有唸出，整句合成約 3 秒、首句約 1.2 秒）。電話裡自我介紹改叫「傑尼斯」。

The Chinese voice model deletes English words, so "I am …" went silent after the Chinese part. Fix: transliterate English into Chinese sounds, or switch to a bilingual model (verified: English spoken, ~3 s full sentence, ~1.2 s first sentence). On calls the assistant introduces itself as 「傑尼斯」.

## Over Protocol / Over／歐柏協議

火腿族無線電用法：講完說 Over，換對方講。老闆講 Over，助理唸接近的中文「歐柏」；聲波大小明確，可偵測講完立即接話。曾試「換你」，最後定版 Over／歐柏。

Ham-radio style: say "Over" when finished. The owner says Over; the assistant says the near-sounding Chinese 「歐柏」. The waveform is distinct, enabling immediate turn-taking detection.

## Safety and Limits / 安全與限制

- 只用專屬帳號低頻率緊急與測試用途；登入保留檔等同帳號本身，當密碼保管；憑證不寫入文件。
Dedicated account only, low-frequency emergency/test use; the saved login equals the account itself — guard it like a password; no credentials in documents.
- 免費中繼額度有限，緊急保底同時送中文語音訊息說明。
Free relay quota is limited; fallback is a simultaneous Chinese voice message.
- 網頁版改版可能讓自動化失效，需維護。
Web client changes may break automation; maintenance required.

## Verification / 驗證紀錄

2026-12-23 凌晨：單向中文通話對方親耳確認；雙向一問一答成功；多輪五輪完成；快速管線五輪停頓 2.2–2.7 秒；來電自動接聽監聽啟動。

Early 2026-12-23: one-way Chinese call confirmed by ear; duplex Q&A succeeded; five multi-turn rounds completed; fast pipeline 2.2–2.7 s pauses; incoming auto-answer listener started.

## Thinking Model / 思考模式

老闆怎麼問、助理怎麼回答，兩邊思考模式怎麼跑，整理在 [THINKING-MODEL.md](THINKING-MODEL.md)：老闆提方向、Over 協議、封包問題、問其他模型、決定分享；助理查證、試做、量測、修正、拿證據回報。
How the owner asks and how the assistant answers — the thinking model behind this build is in [THINKING-MODEL.md](THINKING-MODEL.md): owner sets direction, Over protocol, packet questions, asks other models, decides sharing; assistant verifies, prototypes, measures, fixes, and reports with evidence.


## Streaming-Overlap Duplex / 串流重疊雙向

Streaming overlap, barge-in, voiceprint gate, turn-taking measurements and failures: [STREAMING-DUPLEX.md](STREAMING-DUPLEX.md).
串流重疊、搶話停播、聲紋閘門、語意換手的實測與失敗：[STREAMING-DUPLEX.md](STREAMING-DUPLEX.md)。

## Model Communication / 模型溝通省封包、省 Token

今天學到的模型溝通、封包效率、文言高密度、代碼表、三欄表格與串流雙向整理在 [MODEL-COMMUNICATION.md](MODEL-COMMUNICATION.md)。
Model communication, packet efficiency, Classical-Chinese density, code tables, three-column tables, and streaming duplex are documented in [MODEL-COMMUNICATION.md](MODEL-COMMUNICATION.md).

Contact: ipaper@muse.ai

---

**Attribution note:** If you use our thinking model or approach, please cite the source, link back to this repository, and star it to support the work: https://github.com/ipapermuse/telegram-ai-duplex-call-case-study

<sub>附註：用到我們的思考模式請標來源、連結回 repo、Star 支持。</sub>

## YouTube 實測影片 / Field-Test Video

實測影片：https://www.youtube.com/watch?v=tcDg3-gvmr4 （標題「VID 20261230 025009」，iPaper AI 頻道 https://www.youtube.com/@ipapermuse ，Muse 自己管理）。實測過程看影片，做法看本 repo 紀錄文件。

最終版本註明：可以控制網路內部（LAN）開關——電話中開／關「投射燈前」白名單開關實測成功；也可以叫 Gemini 搜尋網路上的資料——`search_web` 工具真通話呼叫成功、依搜尋結果回答。

Field-test video: https://www.youtube.com/watch?v=tcDg3-gvmr4 (title "VID 20261230 025009", iPaper AI channel https://www.youtube.com/@ipapermuse , managed by Muse). Watch the video for the field test; see the record in this repo for how it works.

Final-version note: it can control a switch inside the local network (LAN) — turning the allowlisted "front spotlight" switch on/off by phone was measured successful; and Gemini can be asked to search the web — the `search_web` tool was called successfully in real calls and answers from search results.

用到我們的思考模式請標來源、連結回 repo、Star 支持。 / If you use our thinking pattern, please credit the source, link back to the repo, and support with a Star.
