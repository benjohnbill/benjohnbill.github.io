# benjohnbill.github.io — study notes

The terms that written pages under `study/` use. Each term is written in
English, exactly as spelled here, in every page, Korean text included. Korean
particles attach to the English word ("client가", "RST를"). A term is never
translated. Rule: `AGENTS.md` § Site rules, "Terms" (user said 2026-11-20).

## Language

### Connections (week13)

**client**:
The program that connects to a server; in the week13 lab, usually `nc`.
_Avoid_: 손님, 클라이언트, 클라

**FIN**:
The packet a kernel sends when its app closes the connection or dies: "I send no more". The other app sees it as `read` returning 0.
_Avoid_: "끝" 신호, 종료 신호

**RST**:
The packet a kernel sends back when data arrives for a connection that no app holds, or for a port where nobody listens. It removes the connection at once.
_Avoid_: 거절 신호, 리셋 신호

**SYN**:
The packet that asks for a new connection.
_Avoid_: 연결 요청

**Accept Queue**:
The line of connections the kernel has finished and the server app has not yet taken with `accept`.
_Avoid_: accept 대기열, 대기열, 기다리는 자리

**backlog**:
The second argument of `listen`: the upper limit of the Accept Queue.
_Avoid_: 백로그, 대기열 크기

**Receive Buffer**:
Per connection, where the kernel keeps received bytes until the app calls `read`.
_Avoid_: 수신 버퍼

**Send Buffer**:
Per connection, where `write` puts bytes for the kernel to send. A successful `write` means only that the bytes are here.
_Avoid_: 송신 버퍼

**old connection**:
A connection whose app has ended on at least one side but that the kernel still keeps (`TIME-WAIT`, `FIN-WAIT-2`, `CLOSE-WAIT`). On the server side it holds the port.
_Avoid_: 옛 연결, 남은 연결

### Processes

**signal**:
A notice the kernel sends to a process, for example `SIGPIPE`. Distinct from a packet, which travels between kernels.
_Avoid_: 신호, 시그널

**exit code**:
The number a process leaves when it ends. A process killed by a signal leaves 128 + the signal number.
_Avoid_: 종료 코드, 리턴 코드

### Crawlers and defenses (week13)

**bot**:
A program that sends HTTP requests with no person at each step. A crawler is one kind of bot.
_Avoid_: 봇, 로봇, 자동 프로그램

**layer**:
One group of defenses that asks the client the same question (cost, request, identity, volume, test, deal). The crawler page numbers them layer 0 to layer 5.
_Avoid_: 층, 계층, 단계, band

**crawler**:
A bot that fetches many pages, follows their links, and keeps what it reads (for a search index or for AI training data). It can obey robots.txt or ignore it.
_Avoid_: 크롤러, 크롤링 봇, 수집기, spider, 스파이더

**robots.txt**:
A text file at the root of a site that asks crawlers to stay out of some paths. RFC 9309 (2022) defines it. It is a request, not a lock.
_Avoid_: 로봇 배제 파일, 로봇 텍스트

**User-Agent**:
The HTTP request header in which the client names its own software. The client writes it freely, so it is a claim, not a proof.
_Avoid_: 유저 에이전트, UA (in prose), 브라우저 이름

**TLS fingerprint**:
A string made from the fields of the TLS ClientHello that a client sends before any HTTP byte. It identifies the TLS library, not the person.
_Avoid_: TLS 지문, 핑거프린트, 지문

**JA4**:
One format of TLS fingerprint (FoxIO). It sorts the ciphers and extensions before it hashes, so a shuffled order gives the same value. JA3 (2017) is the older format that hashes them in wire order.
_Avoid_: JA4 지문, 제이에이포

**reverse DNS**:
A check of a client IP: look up the name of the IP, check the domain (for example `googlebot.com`), then look up that name and check it gives the same IP.
_Avoid_: 역방향 DNS, 역DNS, rDNS (in prose)

**rate limit**:
A rule that rejects a client after N requests in a time window, usually with HTTP 429. The key is often the IP address, sometimes an account or API key.
_Avoid_: 속도 제한, 요청 제한, throttle, 스로틀

**residential proxy**:
A paid network that sends a crawler's requests out through the IP addresses of home and mobile connections, so each request can come from a different household.
_Avoid_: 주거용 프록시, 가정용 프록시, 레지덴셜 프록시

**headless browser**:
A real browser engine (for example Chrome) that runs with no screen and is driven by a program. It runs JavaScript and sends real browser bytes.
_Avoid_: 헤드리스 브라우저, 무화면 브라우저

**proof of work**:
A challenge that makes the client spend CPU before the server answers: find a number whose hash starts with N zeros. Anubis is one tool.
_Avoid_: 작업 증명, PoW (in prose), 계산 시험

**CAPTCHA**:
A test that a person is meant to pass and a program is meant to fail, for example an image puzzle.
_Avoid_: 캡차, 보안 문자

**tarpit**:
A response that holds a flagged client: it sends bytes very slowly or never answers, so the connection stays open and the client wastes time.
_Avoid_: 타르핏, 끈끈이, 늪

**honeypot**:
A link or path that no person reaches (hidden or disallowed in robots.txt). A client that requests it shows that it is a bot.
_Avoid_: 허니팟, 함정, 미끼

**crawl-to-refer ratio**:
For one company, the number of pages its crawlers fetch for each visitor its products send back to the site. Cloudflare publishes it.
_Avoid_: 크롤링 대 유입 비율, 수집 대비 방문 비율

### Web server (week13)

The team repository `mini-webserver` defines the last two terms. This file spells them the same way.

**Reverse Proxy**:
A server that takes the client's request in front of another server (the upstream), and sends it on or answers from its cache. The client sees only the Reverse Proxy.
_Avoid_: 리버스 프록시, 역방향 프록시

**upstream**:
The server behind a Reverse Proxy that makes the real response. In `mini-webserver`, `proxy_fetch` connects to it.
_Avoid_: 원 서버, 오리진, origin

**cache**:
In this page, the store of the Reverse Proxy: a key (method and path) maps to a full upstream reply that it can send again. A request whose key is not there is a cache miss.
_Avoid_: 캐시, 캐싱, 저장소

**Concurrency model**:
The method that the server uses to serve more than one connection at the same time: `iter`, `fork`, `pool`, or `epoll`.
_Avoid_: 동시성 모델, mode, strategy

**Worker**:
An execution unit (a thread or a process) that serves one connection at a time. In `iter` the main loop is the only Worker. `epoll` has no Worker.
_Avoid_: 워커, thread (for a Worker of any model), handler

### Neural networks (week14-15)

In these pages, "layer" means a neural network layer, not a crawler-defense layer. Two terms here are Korean, 이미지 샘플 and 픽셀 밝기: `mnist` has no code name for them (`AGENTS.md`, "Terms").

**neuron**:
One unit of a layer. It holds one number for each input image: its activation.
_Avoid_: 뉴런, 노드, 신경 세포

**layer**:
In a neural network, one step that turns the activations of the previous layer into new activations. In `mnist`, an `Affine` and the `ReLU` after it.
_Avoid_: 층, 계층

**hidden layer**:
A layer between the input and the output. `TwoLayerNet` has one, with 128 neurons.
_Avoid_: 은닉층, 숨은 층

**weight**:
The number on one connection between two neurons. One layer keeps its weights in one matrix, `W`.
_Avoid_: 가중치, 웨이트

**activation**:
The number that a neuron holds after its layer runs.
_Avoid_: 활성화, 활성화 값, 활성값

**activation function**:
The function that a layer applies to each value after the weighted sum: sigmoid or `ReLU`.
_Avoid_: 활성화 함수

**sigmoid**:
The activation function `1 / (1 + exp(-x))`. It puts each value between 0 and 1. The 3Blue1Brown video uses it; `mnist` does not.
_Avoid_: 시그모이드, 로지스틱 함수

**ReLU**:
The activation function `max(0, x)`, the class `ReLU` in `mnist`.
_Avoid_: 렐루, 램프 함수

**Affine**:
The `mnist` layer class that computes `x @ W + b`.
_Avoid_: 아핀, 완전연결층, fully connected layer

**logits**:
The output of the last `Affine`: one score per class, not a probability. It can be negative or above 1.
_Avoid_: 로짓, 점수 벡터

**softmax**:
The function that turns a group of scores into nonnegative weights that sum to 1. It keeps the order of the values.
_Avoid_: 소프트맥스

**batch**:
The images that one forward pass handles together. In `mnist`, they are the rows of `x`: `(batch_size, 784)`.
_Avoid_: 배치, 묶음

**이미지 샘플**:
One image in a batch: one row of `x` and of every array computed from it. The hand-calculation Notes use three, A, B, and C.
_Avoid_: 샘플 (alone), 입력 (for one image), data point

**픽셀 밝기**:
The value of one pixel of an 이미지 샘플: one column of `x`. MNIST scales it to 0–1 (`src/data.py` divides by 255). The hand-calculation Notes use small integers.
_Avoid_: 입력 (for one pixel), 입력값, pixel value

**shape**:
The size of each axis of a NumPy array, for example `(784, 128)`.
_Avoid_: 모양, 형상, 차원

**loss**:
One number that tells how far the predictions are from the correct labels. Training makes it smaller.
_Avoid_: 손실, 오차, 비용

### LLM (week14-15)

**token**:
One unit of text that the model reads or writes. In `LLM-from-scratch`, a token is a run of UTF-8 bytes.
_Avoid_: 토큰, 단어 (for a token)

**token ID**:
The number of a token in the vocabulary. The model takes a list of token IDs, not text.
_Avoid_: 토큰 번호, 번호 (alone), 인덱스

**vocabulary**:
The table of every token that the tokenizer knows, each with its token ID. Its size is `vocab_size`: 4 special tokens + 256 byte tokens + the merge tokens. It is also the number of rows of `tok_emb`.
_Avoid_: 사전 (it collides with 사전 학습), 어휘, 단어장

**byte token**:
A token that holds one byte, 0–255. Its token ID is the byte value + 4 (IDs 4–259).
_Avoid_: 바이트 토큰, 기본 토큰

**merge token**:
A token that BPE makes from one pair. Its bytes are the bytes of the two tokens, in order. Its IDs start at 260.
_Avoid_: 병합 토큰, 합친 토큰

**fragment token**:
A token whose bytes do not make whole UTF-8 characters: it holds part of a character, so alone it decodes to a �. Some are byte tokens (128–255), some are merge tokens (for example `[eb 84]`, the first two bytes of "너").
_Avoid_: 조각 token, byte 조각

**multi-token character**:
A character of a text whose bytes the tokenizer puts into two or more tokens, all of them fragment tokens. Decoding those tokens together gives the character back. Every Hangul character has 3 bytes. The vocabulary decides into how many tokens they go. Not a token that holds several characters, such as " 영화".
_Avoid_: split character, 깨진 글자 (for this), 글자째 남지 않은 글자

**broken character**:
A � (U+FFFD) in decoded text, where the bytes do not form a valid character: a fragment token without the rest of its character next to it.
_Avoid_: 깨진 글자 (alone), 깨짐

**pair**:
Two tokens next to each other in a list of token IDs, in that order.
_Avoid_: 쌍, 짝, 인접 쌍

**BPE**:
Byte pair encoding: the tokenizer that joins the most frequent pair into a new merge token again and again, until the vocabulary reaches its size or no pair occurs twice.
_Avoid_: 바이트 페어 인코딩, 토크나이저 (for BPE alone)

**sample**:
One (input, target) pair that `GPTDatasetV1` cuts from the list of token IDs: `dataset[i]`. Both rows have `max_length` tokens. The target row is the input row moved one token later. Not the sampling step of generation (picking one token by probability).
_Avoid_: 조각 (for a sample), 샘플, 윈도, chunk

**attention**:
The step in a `TransformerBlock` that gives each **token** an output vector built from the **value** vectors of the tokens it can read. Each **query** has a row of **attention weight** values.
_Avoid_: 어텐션, 주의 집중

**query**:
The vector used to score which tokens the current **token** will read.
_Avoid_: 질의, 쿼리

**key**:
The vector used to score how well a **token** matches a **query**.
_Avoid_: 키

**value**:
The vector a **token** supplies to the weighted sum in **attention**.
_Avoid_: 값 벡터

**attention score**:
A score from comparing a **query** with a **key**, before **softmax**.
_Avoid_: 어텐션 점수

**attention weight**:
One **softmax** output for one **query** and one **key**, before **dropout**. All weights for the same query sum to 1.
_Avoid_: 어텐션 가중치

**dropout**:
A training operation that randomly sets elements to zero and rescales the rest to preserve the expected value. In **attention**, the weighted sum can use these changed weights.
_Avoid_: 드롭아웃

**temperature**:
The number that divides the logits before softmax when the model picks the next token. Above 1 it flattens the probabilities; below 1 it sharpens them. The order of the tokens stays.
_Avoid_: 온도

**top-k**:
A limit on the pick of the next token: only the k tokens with the largest logits stay, and the others get probability 0.
_Avoid_: 상위 k개, 상위 k

**embedding**:
A table of trained vectors, one row per index. The model looks up the row of an index and uses it as the vector for that index. In `LLM-from-scratch`, the model starts with two: token embedding (`tok_emb`, one row per token ID) and position embedding (`pos_emb`, one row per position).
_Avoid_: 임베딩, 벡터화

**token embedding**:
The table `tok_emb` (`vocab_size` rows, `emb_dim` columns) and the row it gives for one token ID: a vector for what the token is. The same token gives the same row at every position. Random at first, then trained.
_Avoid_: 토큰 임베딩, 단어 벡터

**position embedding**:
The table `pos_emb` (`context_length` rows) and the row it gives for one position in a sample: a vector for where the token is. The model adds it to the token embedding, so the same token at two positions gives two vectors. Random at first, then trained.
_Avoid_: 위치 임베딩, 위치 정보 (for the table)

**label**:
The correct answer attached to one example. In `mnist`, the digit 0–9; in pretraining, the next token of the text.
_Avoid_: 레이블, 라벨, 정답 (for a label)

**pretraining**:
Training on plain text, where each next token is the label. No person writes the labels.
_Avoid_: 사전 학습, 프리트레이닝

**fine-tuning**:
Further training of a pretrained model on a small set of examples with labels written for one task. In `LLM-from-scratch`, NSMC reviews with a 0 or 1 sentiment label (Day 8).
_Avoid_: 미세 조정, 미세 튜닝, 파인튜닝

**cross entropy**:
The loss that `calc_loss_batch` computes: minus the log of the probability that the model gives to the correct token.
_Avoid_: 교차 엔트로피, 크로스 엔트로피

**causal mask**:
The mask that hides every later token from a token in attention, so each token reads only itself and the tokens before it.
_Avoid_: 인과 마스크, 마스크 (alone)

**multi-head attention**:
Attention that splits each **query**, **key**, and **value** vector into `H` equal parts (heads, `head_dim = d_out / H` features each), runs attention once per head, then joins the parts and mixes them with `out_proj`. In `LLM-from-scratch`, `MultiHeadAttention.forward` (Day 5).
_Avoid_: 멀티헤드 어텐션, 다중 헤드

**one-hot**:
A vector as long as the vocabulary with a 1 at one token ID and 0 everywhere else. Multiplying it by `tok_emb` gives the row of that token ID; the code looks the row up instead.
_Avoid_: 원핫, 원-핫 벡터

**hyperparameter**:
A number that a person sets before training and that training does not change, such as `emb_dim`, `n_heads`, `context_length`, or the learning rate.
_Avoid_: 하이퍼파라미터, 초매개변수

**parameter**:
One number inside the model that training changes, such as one entry of a weight matrix or of `tok_emb`. The parameter count is the model size.
_Avoid_: 파라미터, 매개변수, 가중치 (for all parameters)

**training step**:
One update of the parameters: take one batch of token windows from the training text, compute the loss, run backward, and change every parameter once. One epoch is as many training steps as the training text has batches (392 for Basic).
_Avoid_: 스텝, 학습 단계, 반복 (for one update)

**epoch**:
One pass of training over the whole training text.
_Avoid_: 에폭, 회차

**tokens seen**:
The number of tokens that training has used so far: the tokens in one epoch times the epochs.
_Avoid_: 학습량 (alone), 본 토큰 수

**train loss**:
The loss on text the model trains on. The `experiments/` scripts average it over 20 random training batches.
_Avoid_: 학습 손실, 훈련 loss

**val loss**:
The loss on text the model never trains on (`nsmc_lm_val.txt`). It shows how well the model predicts the next token of new text.
_Avoid_: 검증 손실, test loss, 테스트 loss

**overfitting**:
The state in which train loss keeps falling while val loss stops or rises: the model fits its training text, not new text.
_Avoid_: 과적합, 외우기

**underfitting**:
The state in which train loss itself stays high: the model does not yet predict even its training text well.
_Avoid_: 과소적합, 학습 부족

**early stopping**:
Training that measures val loss at fixed intervals, stops when val loss no longer falls, and keeps the parameters from the point where val loss was lowest.
_Avoid_: 조기 종료, 조기 멈춤, 일찍 멈추기

**seed**:
The start number of the random number generator. It fixes the first weights, the batch order, and the positions that dropout zeroes. The same settings with the same seed give the same result.
_Avoid_: 시드, 랜덤 시드값

**seed spread**:
The largest minus the smallest value of one measure over runs that differ only in their seed. Two settings differ only when every seed of one gives a lower value than every seed of the other: their ranges do not overlap.
_Avoid_: 흔들림, 오차, 노이즈

**independent variable**:
What an experiment changes on purpose between runs, to see its effect. In these experiments: the epochs, the dataset size, tokens seen, or `vocab_size`. Everything else stays the same, except the seed.
_Avoid_: 바꾼 설정, 설정 (alone), 실험 변수, 조작 변수

**dataset size**:
The number of characters of training text that the model trains on: the first 100,000 characters of `nsmc_lm_train.txt` (Light) or all 1,378,687. Not the text that BPE counts to build the vocabulary.
_Avoid_: 학습 글 크기, 데이터 양, 글의 양

**dependent variable**:
What an experiment measures in each run, such as the broken character share, the repetition rate, or val loss.
_Avoid_: 결과값, 지표 (alone), 종속 변수

**LayerNorm**:
The step that shifts and scales each token vector to mean 0 and variance 1, then rescales and shifts it with trained values. In `TransformerBlock`, these are `norm1` and `norm2`. After the last block, it is `final_norm`.
_Avoid_: 층 정규화, 정규화 (alone)

**shortcut**:
The addition of a step's input to its output in `TransformerBlock`: once around attention, once around `FeedForward`.
_Avoid_: 잔차 연결, 지름길, 스킵 연결

**repetition rate**:
In a generated text, the share of 3-token groups that already appeared earlier in the same text. 0 means no repeat.
_Avoid_: 반복률, 반복 비율

**no-answer**:
An output that does not answer the question: the model continues another kind of text (a review, a line of dialogue) instead. Problem 4 in the `LLM-from-scratch` README.
_Avoid_: 무응답, 답 안 함, 동문서답

**RLHF**:
Reinforcement learning from human feedback: training after fine-tuning in which people rank the model's answers and the model learns to give the higher-ranked ones. `LLM-from-scratch` does not use it.
_Avoid_: 인간 피드백 강화학습, 강화학습 (for RLHF)

**ablation study**:
An experiment that removes or changes one part of the model at a time, with everything else the same, to measure what that part adds. In these experiments: the dropout rate, LayerNorm, and shortcut.
_Avoid_: 제거 실험, 부품 빼기 실험, 절제 연구

**scaling law**:
The measured rule that loss falls as a power law when the parameter count, the dataset size, or the compute grows.
_Avoid_: 스케일링 법칙, 규모 법칙

**compute budget**:
The most compute that training may use. In these experiments: under 2 hours of CPU time to judge one setting with 4 seeds (he chose this limit).
_Avoid_: 계산 예산, CPU 시간 한계, 시간 한계

**compute-optimal training**:
Training that splits a fixed compute budget between the parameter count and tokens seen so that the loss is lowest. Both grow at the same rate.
_Avoid_: 최적 학습, 계산 최적

**Light**:
The smaller of the two model scales that the template defines: `vocab_size` 1,000, context 64, `emb_dim` 128, 4 heads, 2 layers. The stage 1 experiments start from it.
_Avoid_: 라이트, 경량 모델, 작은 모델

**Basic**:
The larger of the two model scales that the template defines: `vocab_size` 3,000, context 128, `emb_dim` 192, 6 heads, 4 layers.
_Avoid_: 베이직, 기본 모델, 큰 모델

**training from scratch**:
Training that starts from random parameters. The Light model trains from scratch.
_Avoid_: 처음부터 학습, 맨땅 학습, 스크래치 학습

**transfer learning**:
Training that starts from the parameters of a model after pretraining, for new text or a new task. In this project: KoGPT2.
_Avoid_: 전이 학습, 이전 학습

**bits per byte**:
The loss per UTF-8 byte of text, in bits, instead of per token. It does not depend on the tokenizer, so models with different tokenizers can be compared on the same text.
_Avoid_: 바이트당 비트, 바이트당 loss

**decoding strategy**:
The rule that picks the next token from the model's probabilities during generation: greedy, temperature, or top-k. It changes the output without changing the model.
_Avoid_: 디코딩 전략, 생성 방식, 샘플링 방법

**neural text degeneration**:
Generated text that is bland and repeats itself, although the model predicts the next token well. Repetition rate measures one sign of it.
_Avoid_: 텍스트 퇴화, 반복 붕괴

**fertility**:
The average number of tokens that a tokenizer makes from one word (the text between two spaces). 1 means every word is one token.
_Avoid_: 분할률, 토큰 비율, 쪼개짐 정도

**exploratory experiment**:
An experiment run to find relations and form hypotheses. Its prediction is written after the results, or not at all.
_Avoid_: 탐색 실험, 탐색적 연구

**confirmatory experiment**:
An experiment that tests a hypothesis and a judgment rule written before the run.
_Avoid_: 확증 실험, 검증 실험

**HARKing**:
Hypothesizing after the results are known: presenting a hypothesis formed after the results as if it was formed before them.
_Avoid_: 사후 가설, 끼워 맞추기

**ADR**:
Architecture decision record: a short document for one decision, with its context, the decision, and all its consequences, good and bad. A reversed decision is kept and marked superseded.
_Avoid_: 결정 기록, 의사결정 문서

**stage**:
One of the three parts of the LLM experiments above the TODOs: stage 1 runs experiments on the Light model, stage 2 loads pretrained KoGPT2 into `GPTModel`, stage 3 makes the model answer in conversation.
_Avoid_: 단계 (for a stage), 스테이지

### Product exploration (week16)

**Creative synthesis**:
A proposal that connects distinct work contexts, suggests an approach the recipient had not considered, and changes what they try next. The contexts can come from one person or several.
_Avoid_: 창의적 융합, 맥락 융합

**Malleable**:
A browser concept that lets people arrange a web page themselves or ask for a change.
_Avoid_: 맬리어블, 말리어블
