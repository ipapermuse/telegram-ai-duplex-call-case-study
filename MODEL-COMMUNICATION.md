# 模型溝通省封包、省 Token 與串流雙向 / Model Communication: Packet, Token, and Streaming Duplex

**iPaper®** · 台灣台中 / Taichung, Taiwan · https://ipapershop.com.tw
GPS 24.183177, 120.647252 · 2026-12-23

關鍵字 / Keywords: model-to-model communication, token saving, semantic density, Classical Chinese, code table, PACT, TOON, gzip Content-Encoding, codeword verification, streaming duplex, barge-in, voiceprint gate, turn-taking, 模型溝通，省 token，高語義密度，文言文，代碼表，三欄表格，封包效率，驗證碼，串流雙向，搶話停播，聲紋，台灣台中 iPaper

> 只公開做法與量測，不含帳號、電話、憑證、金鑰或私人資料。
> Method and measurements only. No accounts, phone numbers, credentials, keys, or private data.

## 一句話結論 / Conclusion

封包靠 gzip，token 靠高語義密度文字加代碼表加三欄表格，雙向靠串流重疊邊聽邊預判。模型不會執行解壓程式；先送金鑰、先講好編碼都改變不了。

Packets: gzip. Tokens: high-semantic-density text plus code tables plus three-column tables. Duplex: streaming overlap with prediction while listening. Models do not execute decompression programs; sending a key first or agreeing on an encoding first does not change that.

## 實測不可行 / Measured Failures

1. QR 圖：文字 129–742 token 全對，QR 圖固定約 1126 token 且解不出或幻覺。QR 只能程式解碼，不能靠模型看圖解。
QR images: text 129–742 tokens and correct; QR images about 1126 tokens and unreadable or hallucinated. Decode QR by program, not by model vision.

2. gzip 加 Base64 當內容：傳輸量省 19%–74%，模型解碼 0/4。純 Base64 更貴，解碼只對 1/4。
gzip plus Base64 as content: 19%–74% smaller, model decoding 0/4. Plain Base64 costs more and decoded correctly only 1/4.

3. 先送解壓金鑰再送小檔：同封先給解壓程式 0/3，兩輪制先送金鑰再送檔 0/2，模型假裝開鎖亂猜。語言層代碼表查表 1/1 正確，逐字元移位金鑰 0/2。
Key first, payload second: decoder in the same packet 0/3; two-round key first 0/2; the model pretends to unlock and guesses. Language-level code tables work 1/1; character-shift keys fail 0/2.

4. 聲波 GibberLink / ggwave：真的有人做出來，效率快是跟 AI 講人話比，省合成與辨識；吞吐約 8–16 bytes/秒，跟文字整包比慢很多。
GibberLink / ggwave is real. It is faster than AI speaking human speech because it skips synthesis and recognition; at about 8–16 bytes/s it is far slower than a text packet.

5. 數學函數、立體圖藏字：傳的是聲音波形或藏得進去，接收模型視覺解碼不可靠。潛在空間傳 hidden states 密度最高，但公開 API 不開放。
Math functions and 3D steganography carry waveforms or hidden text that receiver vision cannot reliably decode. Latent hidden-state transfer is densest, but public APIs do not expose it.

## 封包效率 / Packet Efficiency

API 傳輸層 gzip 打包整包 JSON：實測 10067 到 518 bytes，傳輸省 95%，模型正確理解；但 token 與明文完全相同，省頻寬不省額度。已落實：大包自動 gzip，明文備援保留。

Transport-layer gzip for the whole JSON body: 10067 to 518 bytes, 95% smaller, correctly understood; token count identical to plaintext. It saves bandwidth, not quota. Implemented with plaintext fallback.

## 省 Token 三招 / Three Token Savers

1. 高語義密度文言包：文言文一字多義，實測 prompt token 省 11.2%，正確率全對。詩式只省 3.6%，不採用。數字、驗證碼、否定寫全。
Classical-Chinese high-density packets: 11.2% fewer prompt tokens, all correct. Poetry saved only 3.6% and is not used. Numbers, codewords, and negations stay explicit.

2. 代碼表：常用規則編號定義一次，同包多任務只傳代號，實測省 40.5%，正確率全對。單任務不用，表未攤提反貴 75.5%。必須寫明共 N 行勿省略。
Code tables: define rules once, send codes for many tasks in one packet; 40.5% saved, all correct. Never for a single task, where it cost 75.5% more. Always state the expected line count.

3. PACT 三欄加 TOON 表格：表頭只寫一次、每列只寫值，欄位收斂 action/state/result，實測省 43.6%，正確率全對。深巢狀不用。
PACT three columns plus TOON tables: header once, values per row, action/state/result; 43.6% saved, all correct. Not for deep nesting.

驗證像掃條碼：每包埋 codeword，答錯改白話重問，不把錯的當對的。
Verification is like barcode scanning: embed a codeword in every packet; on mismatch, re-ask in plain language.

## 模型協議 / Model Protocol

現有兩個模型個別同意只限此法：文言高密度、代碼表、三欄表格、gzip 封包、codeword 驗證、答錯改白話。新模型加入先問只限此法同不同意，同意才接入並回報。

Both current models individually agreed to this method only: high-density Classical Chinese, code tables, three-column tables, gzip packets, codeword verification, plain-language retry. New models are asked first; only agreement allows onboarding.

延伸可實測：前綴快取、模型自選格式、協議編號、草稿式輸出、三元組包、少送不相關內容。每一項驗證碼通過才採用。

Next candidates: prefix caching, model-chosen formats, protocol IDs, draft-style output, triple packets, sending less irrelevant context. Each must pass codeword verification before adoption.

## 串流雙向 / Streaming Duplex

雙向不需要 Over，Over 只作備援。串流重疊是兩邊封包同時互傳，邊聽邊預判、邊講第一句，打斷立刻停。優勢在助理端即時預判，人自然講自然停。

Duplex needs no Over; Over is only a fallback. Streaming overlap means packets flow both ways at once: predict while listening, speak the first clause early, stop instantly on interruption. The assistant predicts in real time; the human speaks naturally.

實通進展：搶話停播與聲紋認人實通通過，停頓 2.50–3.57 秒；串流版第一聲 0.45–0.69 秒命中預判，正式回答 1.93–4.78 秒未達 1 秒，附和「嗯」誤停失敗。下一步修換手靜音、附和分類優先於聲紋、環境音不觸發、回答品質。

Field results: barge-in and voiceprint passed live at 2.50–3.57 s pauses; streaming first sound hit 0.45–0.69 s on prediction hits, meaningful answers took 1.93–4.78 s, and backchannel acknowledgement falsely stopped playback. Next: endpoint silence, backchannel classification before voiceprint, ambient-noise rejection, answer quality.

主流做法全管線串流重疊加預判加語意換手加立即取消，停頓約 0.5–0.8 秒。我們在免費、無顯示卡、通話封包被擋還能打真電話的限制下有突破，速度成熟度還沒優於主流。

Mainstream pipelines stream and overlap everything with prediction, semantic turn-taking, and instant cancellation, reaching about 0.5–0.8 s. Our breakthrough is under free, no-GPU, blocked-packet constraints with a real phone call; speed and maturity do not yet beat the mainstream.

## 思考模式 / Thinking Model

老闆提概念：壓縮、聲波、文言文、代碼表、串流同時互傳。助理查論文與 GitHub、問其他模型原文、寫小實測用 codeword 驗證、落實技能執行檔、實通親耳驗證。沒實測不宣稱，答錯改白話，學起來就要用。

The owner proposes concepts: compression, sound waves, Classical Chinese, code tables, simultaneous streaming. The assistant checks papers and GitHub, asks other models verbatim, runs codeword-verified measurements, writes the skill execution file, and verifies live by ear. No claim without measurement; wrong answers retry in plain language; learned means used.
