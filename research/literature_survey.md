# Evidence from 23 research publications

## Scope and method

This targeted review starts with the three papers in the project slides. It follows the data from flow creation to graph maintenance, retrieval and evaluation. Searches used author manuscripts, proceedings, publisher pages and the LANL release. The sources were checked on 29 December 2026 according to the development machine. Each title links to the version used. An arXiv label means the manuscript was consulted and makes no assertion of peer review. Some entries report qualitative comparisons where only abstracts were reviewed. This is a targeted review, without a systematic search or independent replication.

**What changes the design.** LANL periodically reports persistent connections. A line therefore provides evidence for one report, and distinct line counts alone cannot establish unique sessions. Temporal graph research shows why event order matters. Prior work already addresses index updates and temporal graphs, so novelty must be tested at the level of a precise workload. The proposed evaluation pairs traceability with update consistency. The last paragraph in each entry is our interpretation.

## The three starting references

### 1. [From Local to Global: A Graph RAG Approach to Query-Focused Summarization](https://arxiv.org/abs/2404.16130)

Darren Edge, Ha Trinh, Newman Cheng, Joshua Bradley, Alex Chao, Apurva Mody, Steven Truitt, Dasha Metropolitansky, Robert Osazuwa Ness, Jonathan Larson · 2024 arXiv

Can retrieval summarize a whole corpus? Edge and colleagues extract entities, partition their graph and combine answers from community summaries.

**Evidence.** On podcasts and news, judges preferred global responses for comprehensiveness in 72–83% and 72–80% of comparisons respectively. They also measured diversity, with variation by corpus.

**Implication for this project.** Preference does not establish factual coverage. Use a denominator of eligible records per time window and measure unsupported claims separately.

### 2. [E-GraphSAGE: A Graph Neural Network based Intrusion Detection System for IoT](https://arxiv.org/abs/2103.16329)

Wai Weng Lo, Siamak Layeghy, Mohanad Sarhan, Marcus Gallagher, Marius Portmann · 2022 IEEE/IFIP NOMS, 2021 preprint

The authors classify flows by passing edge features through a neighbourhood aggregation model.

**Evidence.** Table of weighted F1 reports 1.00 on BoT-IoT, 0.81 on NF-BoT-IoT, 0.87 on ToN-IoT and 0.63 on NF-ToN-IoT. The ToN-IoT baseline ties the model.

**Implication for this project.** A classification gain cannot establish interpretability. Keep edge attributes and test whether each answer points back to the correct events.

### 3. [GRAL: A GNN-RAG-LLM Framework for Intelligent Cybersecurity Alert Correlation and Analysis](https://www.mdpi.com/2073-8994/18/8/1334)

Deng Zhang, Juan Wang, Hanjun Gao, Yuyao Feng, Chengliangyi Xia, Daijie Sun and Gang Shen · 2026 Symmetry 18(8), 1334

GRAL correlates alerts across assets with temporal attention, retrieved threat knowledge and a language model. Its graph uses a 72-hour horizon.

**Evidence.** On 1,000 annotated operational alerts, authors report 87% macro precision, 97% macro recall, 9.1% binary false positives and 92.5% compression.

**Implication for this project.** The targets are alerts in one operational setting. Our unlabeled flows require evidence completeness and uncertainty tests. No threat lookup is part of M1.

## Network measurement and extraction

### 4. [Unified Host and Network Data Set](https://arxiv.org/abs/1708.07518)

Melissa J. M. Turcotte, Alexander D. Kent, Curtis Hash · 2018 book chapter, 2017 preprint

The authors release enterprise observations while reducing identity exposure. They stitch directional exports using ports, resolve names and de-identify fields.

**Evidence.** The LANL release has 89 network days. Section 2 reports roughly 70% of biflows with a zero packet counter on one side and documents periodic reports of persistent flows.

**Implication for this project.** Direction is inferred and updates may share a start. Test whether rankings change under alternative treatment of repeated reports. Retain the observed rows until validated.

### 5. [Towards a Standard Feature Set for Network Intrusion Detection System Datasets](https://arxiv.org/abs/2101.11315)

Mohanad Sarhan, Siamak Layeghy, Marius Portmann · 2021 arXiv

To compare extraction across networks, the study contrasts standard 12- and 43-feature NetFlow representations and original features.

**Evidence.** On the ToN-IoT variants, Table 11 gives weighted multiclass F1 of 0.98 with the extended representation versus 0.60 with basic NetFlow. Detection rates vary by class.

**Implication for this project.** These are classifier metrics. Version the data dictionary and compare feature availability before testing transfer of retrieval rules.

### 6. [A Novel Approach to Network Traffic Analysis: the HERA tool](https://arxiv.org/abs/2501.07475)

Daniela Pinto, Ivone Amorim, Eva Maia, Isabel Praça · TrustCom 2024, 2025 preprint

HERA addresses inconsistencies in deriving and labelling flow tables by exposing feature selection in its extraction tool.

**Evidence.** The UNSW-NB15 study reports successful flow and label generation and compares downstream precision, recall, F1 and accuracy.

**Implication for this project.** One lab benchmark cannot validate LANL stitching. A future lab should independently count endpoints and check timestamp semantics before model evaluation.

## Retrieval and evidence

### 7. [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401)

Patrick Lewis, Ethan Perez, Aleksandra Piktus, Fabio Petroni, Vladimir Karpukhin, Naman Goyal, Heinrich Küttler, Mike Lewis, Wen-tau Yih, Tim Rocktäschel, Sebastian Riedel, Douwe Kiela · 2020 NeurIPS

Lewis and colleagues combine a trainable retriever over Wikipedia with a generator. They compare shared passages with token-dependent evidence.

**Evidence.** Open-domain QA and generation experiments report leading scores on three QA tasks plus improvements in factuality and specificity over a parametric comparator.

**Implication for this project.** Document retrieval may omit low-frequency links. Compare against exact database answers at equal evidence budgets in M3.

### 8. [Dense Passage Retrieval for Open-Domain Question Answering](https://arxiv.org/abs/2004.04906)

Vladimir Karpukhin, Barlas Oğuz, Sewon Min, Patrick Lewis, Ledell Wu, Sergey Edunov, Danqi Chen, Wen-tau Yih · 2020 EMNLP

A dual encoder learns question and passage representations to improve open-domain retrieval.

**Evidence.** Across question-answering benchmarks, the reported improvement over lexical retrieval is 9–19 percentage points in top-20 passage accuracy.

**Implication for this project.** Retrieving an answer-bearing passage differs from retrieving all supporting IDs. Measure set recall on multi-record answers.

### 9. [Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection](https://arxiv.org/abs/2310.11511)

Akari Asai, Zeqiu Wu, Yizhong Wang, Avirup Sil, Hannaneh Hajishirzi · 2024 ICLR, 2023 preprint

Self-RAG learns when to retrieve and when to critique generated responses using reflection tokens.

**Evidence.** Across QA, fact verification and long-form generation, authors report improvements in factuality and citation accuracy over selected conversational and retrieval baselines.

**Implication for this project.** Self-critique cannot establish evidence validity. Test citations by joining every ID to a raw line and introduce unanswerable questions.

### 10. [LightRAG: Simple and Fast Retrieval-Augmented Generation](https://arxiv.org/abs/2410.05779)

Zirui Guo, Lianghao Xia, Yanhua Yu, Tu Ao, Chao Huang · 2025 Findings of EMNLP, 2024 preprint

LightRAG separates low-level entity retrieval from broader relational retrieval and supports index additions.

**Evidence.** On agriculture, computing, law and mixed document collections, authors report gains on judged answer criteria and retrieval efficiency.

**Implication for this project.** This is direct prior work on incremental retrieval. Test whether late flows update historical counts correctly and quantify which cached summaries become invalid.

### 11. [HippoRAG: Neurobiologically Inspired Long-Term Memory for Large Language Models](https://arxiv.org/abs/2405.14831)

Bernal Jiménez Gutiérrez, Yiheng Shu, Yu Gu, Michihiro Yasunaga, Yu Su · 2024 NeurIPS

HippoRAG uses a knowledge graph and personalized PageRank to retrieve indirect evidence in one step.

**Evidence.** Multi-hop retrieval on MuSiQue, 2Wiki and HotpotQA includes recall at five. The authors report 6–13 times faster retrieval than an iterative comparison in their setting.

**Implication for this project.** Document relevance differs from network causality. Compare diffusion with bounded exact neighbours, especially where shared services dominate.

## Structured graph creation and maintenance

### 12. [Streamlining Knowledge Graph Creation with PyRML](https://arxiv.org/abs/2505.20949)

Andrea Giovanni Nuzzolese · 2025 arXiv

PyRML turns structured sources into RDF through explicit mapping rules and a Python interface.

**Evidence.** The mapping experiments report a mean CSV execution time of 1.06 s versus 1.79 s for RMLMapper for the cases studied.

**Implication for this project.** RDF materialization timings do not predict Bolt ingestion. Evaluate a versioned mapping contract by reconstructing every field of sampled edges.

### 13. [Publication and Maintenance of Relational Data in Enterprise Knowledge Graphs (Revised Version)](https://arxiv.org/abs/2603.04184)

Vânia Maria Ponte Vidal, Valéria Magalhães Pequeno, Marco Antonio Casanova, Narciso Arruda, Carlos Brito · 2026 revised arXiv manuscript

The authors express relational-to-RDF publication as view maintenance and compute changesets when source rows change.

**Evidence.** The MusicBrainz case illustrates the derived graph and the changes needed to maintain it. The cited result is a worked construction, with no throughput claim used here.

**Implication for this project.** A changing view may discard historical state. Test late corrections against immutable raw partitions and compare affected aggregate keys.

## Temporal and streaming graphs

### 14. [Temporal Graph Networks for Deep Learning on Dynamic Graphs](https://arxiv.org/abs/2006.10637)

Emanuele Rossi, Ben Chamberlain, Fabrizio Frasca, Davide Eynard, Federico Monti, Michael Bronstein · 2020 arXiv

Temporal Graph Networks use event messages and per-node memory to update representations of a dynamic graph.

**Evidence.** Experiments include Wikipedia and Reddit interaction histories, using future-edge average precision and model ablations. They report competitive predictive scores and compute savings.

**Implication for this project.** A learned memory does not preserve an auditable event list. Measure exact evidence recall after updates before considering compressed state.

### 15. [Inductive Representation Learning on Temporal Graphs](https://arxiv.org/abs/2002.07962)

Da Xu, Chuanwei Ruan, Evren Korpeoglu, Sushant Kumar, Kannan Achan · 2020 arXiv

TGAT combines neighbourhood attention and time encoding to represent previously unseen endpoints.

**Evidence.** On benchmark interaction streams including Reddit and Wikipedia and an industrial dataset, authors report competitive inductive link and node prediction results.

**Implication for this project.** Missing future interactions are not proven negatives. Hold out both future intervals and newly seen devices in later prediction experiments.

### 16. [Recurrent Event Network: Autoregressive Structure Inference over Temporal Knowledge Graphs](https://arxiv.org/abs/1904.05530)

Woojeong Jin, Meng Qu, Xisen Jin, Xiang Ren · 2020 EMNLP

RE-NET models events autoregressively with a historical encoder and a same-time neighbourhood aggregator.

**Evidence.** On ICEWS14, ICEWS18, GDELT, WIKI and YAGO, the paper reports competitive multi-step ranking using MRR and Hits metrics.

**Implication for this project.** A predicted link is different from an observed link. Future answers must identify forecasts explicitly and cite only observed records as evidence.

### 17. [Temporal Graph Benchmark for Machine Learning on Temporal Graphs](https://arxiv.org/abs/2307.01026)

Shenyang Huang, Farimah Poursafaei, Jacob Danovitch, Matthias Fey, Weihua Hu, Emanuele Rossi, Jure Leskovec, Michael Bronstein, Guillaume Rabusseau, Reihaneh Rabbany · 2023 NeurIPS Datasets and Benchmarks

TGB standardizes temporal splits and task-specific evaluation across long interaction sequences.

**Evidence.** Social, trade, transaction and transport datasets show large differences in link and node prediction performance. Simple forecasts often win the dynamic node prediction task.

**Implication for this project.** Domain and temporal split determine the ranking. Test persistence and rolling-count baselines before deploying learned temporal representations.

### 18. [Optimizing Differentially-Maintained Recursive Queries on Dynamic Graphs](https://arxiv.org/abs/2208.00273)

Khaled Ammar, Siddhartha Sahu, Semih Salihoglu, M. Tamer Ozsu · 2022 arXiv

Differential maintenance can retain too much state. The authors drop selected intermediate changes and recompute them when needed.

**Evidence.** Continuous paths, components and ranking workloads on graphs including Skitter and LiveJournal show improved scalability under the proposed memory optimizations.

**Implication for this project.** Continuous computation trades memory for recomputation. Record peak memory and tail delay as well as average update time for our affected windows.

### 19. [Estimating PageRank on Graph Streams](https://www.microsoft.com/en-us/research/publication/estimating-pagerank-on-graph-streams/)

Atish Das Sarma, Rina Panigrahy and Sreenivas Gollapudi · 2008 ACM PODS

The work studies estimating random-walk behaviour from a sequence of edges under memory and pass constraints.

**Evidence.** The contribution is algorithmic, covering walk distributions, mixing time and conductance. The relevant measures are stream passes and space. No LANL-style empirical timing is supplied.

**Implication for this project.** Approximation error matters near the top-k cutoff. Track changes in rank order against the exact projection in M2.

## Community detection

### 20. [Fast unfolding of communities in large networks](https://arxiv.org/abs/0803.0476)

Vincent D. Blondel, Jean-Loup Guillaume, Renaud Lambiotte, Etienne Lefebvre · 2008 arXiv

Louvain alternates local modularity improvement and network contraction to identify groups at scale.

**Evidence.** The study demonstrates fast partitions measured by modularity and runtime on a Belgian telephone network with 2.6 million customers and a web graph with 118 million nodes.

**Implication for this project.** High modularity alone cannot justify a behavioural interpretation. Test how projection weights and shared endpoints affect partitions.

### 21. [From Louvain to Leiden: guaranteeing well-connected communities](https://arxiv.org/abs/1810.08473)

Vincent Traag, Ludo Waltman, Nees Jan van Eck · 2018 arXiv, 2019 Scientific Reports

Leiden adds partition refinement to address disconnected communities found under Louvain.

**Evidence.** The authors establish connectivity properties and report improved partition quality and speed on benchmark and empirical networks.

**Implication for this project.** Connectivity within one slice does not identify the same group across time. Measure membership overlap and stability across seeds.

## Database benchmarks

### 22. [The LDBC Social Network Benchmark](https://arxiv.org/abs/2001.02299)

Renzo Angles, János Benjamin Antal, Alex Averbuch, Altan Birler, Peter Boncz, Márton Búr, Orri Erling, Andrey Gubichev, Vlad Haprian, Moritz Kaufmann, Josep Lluís Larriba Pey, Norbert Martínez, József Marton, Marcus Paradies, Minh-Duc Pham, Arnau Prat-Pérez, David Püroja, Mirko Spasić, Benjamin A. Steer, Dávid Szakállas, Gábor Szárnyas, Jack Waudby, Mingxi Wu, Yuchen Zhang · 2020 arXiv technical report, revised specification

LDBC SNB defines reproducible transactional and analytical workloads over generated social graphs.

**Evidence.** It provides data generation, query specifications and benchmark procedures. The deliverable is a protocol covering timing and workload execution, with no engine ranking implied.

**Implication for this project.** The synthetic social graph lacks LANL counter histories. Adopt workload separation, explicit parameters and result validation using real records.

### 23. [In-Depth Benchmarking of Graph Database Systems with the Linked Data Benchmark Council (LDBC) Social Network Benchmark (SNB)](https://arxiv.org/abs/1907.07405)

Florin Rusu, Zhiyi Huang · 2019 arXiv

Rusu and Huang compare native stores under a common LDBC workload, tuning platforms with vendor input.

**Evidence.** They measure 46 queries at four scales, storage and loading on three architectures. TigerGraph led many complex cases while Neo4j generally loaded faster through scale 100.

**Implication for this project.** The versions and comparison engine differ from ours. Separate ingestion, transfer and traversal timings and avoid extrapolation to other stores.
