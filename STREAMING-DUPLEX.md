# Streaming-Overlap Duplex Call: Measurements, Failures, and Architecture

<sub>串流重疊雙向通話：實測、失敗與架構</sub>

**iPaper®** · 台灣台中 / Taichung, Taiwan · https://ipapershop.com.tw
2026-12-23 · Muse 助理實測記錄 / Muse assistant field measurements
主案例 / Main case: [README.md](README.md)

## TL;DR

Free Telegram Web A duplex call via fake-microphone injection and TURN-over-TCP/TLS relay, bypassing a UDP block without a GPU. Live tests: first sound 0.45–3.68 s (0.45 / 0.60 / 0.69 s when prediction hit), meaningful replies 1.93–4.78 s, voiceprint-gated barge-in stop 0.77–0.84 s — with failures published, not hidden. Mainstream stacks pause ~0.5–0.8 s; we do not claim overall superiority. The difference is the constraint set: free, no GPU, blocked packets, a real phone call.

<sub>中文小字：免費繞過 UDP 封鎖與無 GPU 限制的 Telegram 雙向通話實測與失敗數據公開。</sub>


### At a glance / 一眼看懂

```mermaid
flowchart TD
    A["Owner phone — real Telegram call<br/>BOSS 手機真電話"] <--> B["TURN over TCP/TLS relay<br/>中繼繞 UDP 封鎖"]
    B <--> C["Telegram Web A + fake microphone<br/>網頁版＋假麥克風注入"]
    C --> D["Always-on capture → VAD → voiceprint gate<br/>常開錄音→人聲偵測→聲紋閘門"]
    D --> E["Incremental ASR → speculative LLM reply<br/>邊聽邊辨識→預判回答"]
    E --> F["First-clause TTS playback<br/>分句先播第一句"]
    F --> G["Barge-in: classify backchannel, then stop<br/>搶話先分附和，再停播"]
```

| Live measurement / 實通量測 | Result / 結果 |
|---|---:|
| First sound, prediction hit / 第一聲（預判命中） | **0.45 / 0.60 / 0.69 s** |
| First sound, full range / 第一聲全距 | **0.45–3.68 s** |
| Meaningful reply / 正式回答 | **1.93–4.78 s** |
| Voiceprint-gated barge-in stop / 聲紋搶話停播 | **0.77–0.84 s** |
| Mainstream pause reference / 主流停頓對照 | **~0.5–0.8 s** |

<sub>Failures stay published below: backchannel false-stop, ambient false-trigger, meaningful reply not yet under 1 s. / 失敗照樣公布：附和誤停、環境音誤觸發、正式回答未達 1 秒。</sub>

**Documents:** [Main case README](README.md) · [Model Communication](MODEL-COMMUNICATION.md) · [Thinking Model](THINKING-MODEL.md)

<sub>關鍵字 / Keywords: streaming duplex voice call, barge-in, turn-taking, semantic endpointing, speculative generation, voiceprint gate, backchannel, Telegram Web fake microphone, TURN relay, UDP blocked, 串流重疊, 雙向通話, 搶話停播, 附和, 聲紋, 語意換手, 台灣台中 iPaper</sub>

> 只公開做法與量測，不含帳號、電話、憑證。自動化個人帳號可能違反平台條款，只用專屬帳號、低頻率、自行評估風險。
> Method and measurements only. Automating a personal account may violate platform terms; dedicated account, low frequency, at your own risk.


## How This Differs / 我們跟別人差在哪

主流做法（Pipecat／LiveKit 等）已經做到停頓約 0.5–0.8 秒，我們沒有宣稱全面優於主流。差異在限制條件與誠實數據：

Mainstream stacks (Pipecat / LiveKit) already reach ~0.5–0.8 s pauses; we do not claim overall superiority. The difference is the constraint set and honest numbers:

1. **免費、無顯示卡、通話封包被擋，還能打真電話。** Telegram 網頁版 A 版＋假麥克風聲音注入＋免費中繼（TURN over TCP/TLS）繞過 UDP 封鎖，用自己帳號直接打手機，不用付費號碼、不用 SIP trunk、不用 GPU。查無完全相同公開成功案例：VoxLatch 是程式庫加顯示卡，claude-calls-telegram 是 Telethon 加虛擬音訊裝置，ai_agent_chat 是手機瀏覽器加 VPN 不是 Telegram 真電話。
   **Free, no GPU, call packets blocked, still a real phone call.** Telegram Web A + fake-microphone injection + free TURN-over-TCP relay around the UDP block. No identical public case found.

2. **判斷邏輯照論文四代方法落實，不是固定靜音。** 人類規則（可換手點、附和不搶話）→ 連續預測 → 語意判斷（故意插話 vs 無意出聲）→ 全雙工大模型（要 GPU 不採用）。落實：語意完整度判換手、附和與搶話分類、動態靜音 0.30／0.60／1.20 秒、連續 3 次確認換手、邊聽邊預備回答、聲紋認本人（門檻 0.25，本人 cos 0.565–0.864、合成回音 0.047–0.08）才停播。本機 22 項測試全過。
   **Turn-taking from four generations of research, not fixed silence.** Semantic completeness, backchannel vs. interruption classification, dynamic endpointing, speculative replies, voiceprint-gated barge-in. 22 local tests pass.

3. **失敗也公布。** 附和「嗯」實通誤停、環境音句尾誤觸發、正式回答停頓未達 1 秒，全部寫在下面，不挑好的講。
   **Failures published too** — backchannel false-stop, ambient false-trigger, meaningful-reply pause not yet under 1 s.

## Original vs. Referenced: Detailed Breakdown / 原創與參考詳細拆解

English first, Chinese second. We do not claim to have invented WebRTC, TURN, fake microphones, VAD, ASR, TTS, or turn-taking research. The original part is the problem framing, the combination under hard constraints, the live measurements, and the failure fixes.

英文為主、中文為輔。我們不宣稱發明 WebRTC、中繼、假麥克風、人聲偵測、辨識、合成或輪替研究。原創在問題定義、硬限制下的組合、實通量測與失敗修法。

### Ideas from the shop owner / BOSS 的想法

1. **Use a real phone call as the emergency channel.** The assistant must directly call the owner, not rely on a third-party notification bot. Telegram was chosen because it works outside the shop.
   直接打真電話當緊急通道，不靠第三方通知；選 Telegram 是因為店外也能用。
2. **Ham-radio Over protocol.** The owner proposed saying "Over" to hand the turn over, later refined so the owner says Over and the assistant says a Chinese sound-alike. Once true duplex worked, Over became only a fallback.
   火腿族 Over 換手協議；雙向通了以後只作備援。
3. **Voiceprint and sound-shape separation.** The owner pointed out that human voice has amplitude, pitch and rhythm patterns, and that the assistant should remember his voice so ambient sound does not trigger interruptions.
   用聲紋與聲音形狀分本人、環境音，避免誤打斷。
4. **Ask other models and the web, then measure.** Conflicting advice is settled by live-call data, not by opinion.
   問其他模型與網路，衝突用實通數據解決。

### What we built and measured / 我們組裝並實測的

1. **Fake-microphone injection into Telegram Web A plus TURN over TCP/TLS relay-only**, bypassing blocked UDP on a free, no-GPU machine, calling a real phone from our own account. Each component existed; this exact combination for a real Telegram call was not found in public cases.
   假麥克風注入加中繼繞封包打真電話；零件都有，這個組合查無完全相同公開案例。
2. **Chinese TTS root-cause fix:** the synthesizer silently deleted English words, so names were transliterated into Chinese sounds and the assistant introduces itself with the shop cat's name. Packet loss was not the cause.
   中文合成刪英文是斷字根因，改中文音譯與店貓名字。
3. **Voiceprint-gated barge-in:** playback stops only when the interrupting voice matches the owner (threshold 0.25; owner cosine 0.565–0.864, synthesized echo 0.047–0.08). Live barge-in stop took 0.77–0.84 s.
   聲紋認本人人才停播，實通停播 0.77–0.84 秒。
4. **Turn-taking implementation:** semantic completeness, backchannel vs. interruption classification, dynamic endpointing 0.30/0.60/1.20 s, three consecutive confirmations, speculative reply preparation; 22 local tests pass.
   語意換手、附和搶話分類、動態靜音、連續確認、邊聽邊預備；本機 22 項測試全過。
5. **Streaming-overlap pipeline under constraints:** incremental recognition while speaking, first-clause playback, filler overlap, cancellation of unplayed speech. Live first sound reached 0.45–0.69 s when prediction hit; meaningful replies were still 1.93–4.78 s, published as a failure to fix, not hidden.
   串流重疊管線；預判命中第一聲 0.45–0.69 秒，正式回答仍慢，失敗公布。
6. **Honest comparison:** mainstream stacks pause about 0.5–0.8 s and stop barge-in in 0.1–0.3 s. We are slower. Our difference is free, no GPU, blocked packets, real phone, and published failures.
   誠實對照主流速度；我們較慢，差異在免費、無顯示卡、封包被擋、真電話、失敗公布。

### Referenced from others / 參考別人的零件

| Part / 零件 | Source / 來源 | How used / 用法 |
|---|---|---|
| Streaming pipeline, barge-in cancellation | Pipecat, LiveKit Agents | Architecture reference, not adopted as transport |
| Voice activity detection | Silero VAD | Human-voice gate before voiceprint |
| Turn detection | Smart Turn, semantic VAD research | Endpointing direction |
| Speech recognition | Whisper, sherpa-onnx | Incremental and final transcription |
| Speech synthesis | Piper, Kokoro, Sherpa-onnx | Chinese first, mixed-language fallback |
| Turn-taking theory | Sacks/Schegloff/Jefferson, Levinson, VAP, Moshi | Four-generation model; GPU full-duplex not adopted |
| Silence keepalive, pre-synthesis | VoxLatch | Packet-flow stability ideas |
| Barge-in state machine | ai_agent_chat | Interruption handling reference |
| Native duplex model | Gemini Live | Parallel free local test; Telegram bridge unverified |

### One-line difference / 一句話差異

Others built the parts and the fast mainstream stacks. We combined existing parts to make a free, no-GPU assistant place a real Telegram phone call through blocked packets, recognize its owner's voice before stopping, and publish every measured failure.

別人做了零件與快速主流架構；我們把零件組起來，在免費、無顯示卡、封包被擋下打真電話，認本人聲紋才停播，並公布每次量測失敗。

## Latency evolution (live calls) / 延遲演進（實通量測）

| 版本 / Version | 停頓 / Pause | 說明 / Notes |
|---|---|---|
| 初版 / First | 34–40 秒 | 合成冷啟動 32–36 秒 |
| 常駐合成＋靜音保持 / Resident TTS | 6–11 秒 | Over／歐柏協議期 |
| 快速管線 / Fast pipeline | 2.20–2.69 秒 | 輕量中文合成＋辨識＋常用句預合成 |
| 綜合串流 / Stream pipeline | 1.56–2.71 秒 | 分句先播首句、中英拆分 |
| 雙向搶話版 / Barge-in duplex | 2.50–3.57 秒 | 8 輪 6 次真打斷；聲紋閘門實通通過（cos 0.654／0.629，停播 0.77／0.84 秒） |
| 串流重疊版（本機模擬）/ Overlap, local sim | 第一聲 0.55–0.60 秒，正式回答 1.21–1.46 秒 | 增量辨識邊講邊想、填充音重疊 |
| 串流重疊版（實通）/ Overlap, live | 第一聲 0.45–3.68 秒（預判命中 0.45／0.60／0.69），正式回答 1.93–4.78 秒 | 未達 1 秒，見失敗清單 |

主流對照：串流辨識＋串流回答＋分句合成＋打斷取消，首音目標小於 500 毫秒、自然對話小於 800 毫秒；打斷停播約 0.1–0.3 秒。我們搶話停播 0.77–0.84 秒，正式回答仍慢。
Mainstream reference: first audio <500 ms, natural pause <800 ms, barge-in stop 0.1–0.3 s. Our barge-in stop is 0.77–0.84 s; meaningful replies are still slow.

## What streaming overlap means / 串流重疊是什麼意思

兩邊封包同時互傳：常開錄音邊辨識、意思還沒講完就預判準備回答、回答分句先播第一句、對方搶話立即停播取消未播部分。不是火腿族 Over 一進一出；Over 只作備援，雙向時不需要。優勢在助理這邊即時預判，人自然講自然停，助理配合節奏接話。
Both sides send packets simultaneously: always-on recognition, speculative reply preparation before the sentence ends, first-clause playback, immediate barge-in cancellation. Not ham-radio Over turn-taking; Over is only a fallback. The advantage is machine-side prediction while the human speaks naturally.

## Failures (live, 2026-12-23) / 失敗清單

1. 附和「嗯」觸發誤停：聲紋認出本人就停播，附和分類沒先擋下。修法：附和分類優先於聲紋。
   Backchannel "mm" false-stop: voiceprint matched before backchannel classification. Fix: classify first.
2. 環境音／非本人聲音被聲紋拒絕後，句尾 partial 仍觸發打斷。修法：句尾不觸發。
   Ambient speech rejected by voiceprint, but end-of-chunk partial still triggered. Fix: no trigger at chunk end.
3. 正式回答慢：換手靜音最長等 1.71 秒＋模型等待，預判沒命中就串行等。瓶頸是模型延遲本身。
   Meaningful replies slow: endpoint silence up to 1.71 s plus model wait; model latency is the ceiling.
4. 回答品質差：重複、答非所問、辨識錯誤。不拿答非所問換速度，提早預備的空泛回答已退回品質門檻。
   Reply quality weak; empty fast replies were rolled back — speed does not excuse wrong answers.

## Reproduce / verify / 怎麼驗證

1. Confirm media really flows: ICE connected via relay candidates, outbound bytes growing, remote audio level non-zero — a ringing call is not a working call.
2. Measure pause as *meaningful-reply* pause, not first filler sound; publish both, as done above.
3. Test the failure cases on purpose: backchannel "mm" must not stop playback, ambient/non-owner voices must not trigger barge-in, chunk-end partials must not interrupt.
4. Keep credentials, phone numbers, and login profiles out of every published file; the saved login equals the account itself.

<sub>中文小字：先確認媒體真的流動、量正式回答停頓、故意測附和與環境音、憑證不入文件。</sub>

## Next / 下一步

修換手靜音、附和分類優先、句尾不觸發、回答品質；專測附和不誤停與環境音不誤觸發；目標正式回答停頓穩定 1 秒內，再談主流水準 0.5–0.8 秒。Gemini Live 免費本機試接已通（文字與真音訊輸入都有語音回覆），插話打斷與接 Telegram 未驗證，屬平行實驗不宣稱取代。
Fix endpointing, backchannel-first classification, chunk-end trigger, reply quality; dedicated backchannel/ambient tests; target stable sub-1 s meaningful pause. Gemini Live free local test passed for text and real-audio input; barge-in and Telegram bridging unverified — a parallel experiment, not a replacement claim.
