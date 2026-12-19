# Programmable biology and longevity suppliers (2026–2031)

Original research memo dated August 27, 2026. Reconstructed from the prior memo metadata and retrieved content, not the original PDF.

## Thesis
AI compresses biological design and search, while experiments, GMP production, purification, QC, delivery and clinical validation remain physical bottlenecks. Target suppliers enabling regulated throughput rather than predicting the winning therapeutic modality.

## Research universe
Agilent, Danaher, Repligen, Stevanato, West Pharmaceutical, Bio-Techne, IQVIA, Avantor, Cryoport, Aptar, Azenta, Maravai, MaxCyte. Scientific and commercial evidence should be assessed separately.

## Framework
Score bottleneck relevance, regulatory and switching moats, modality breadth, capacity repurposability, recurring revenue, earnings convexity, commercial evidence, valuation, balance sheet and tradability. Scores are research judgments, not an optimized forecast. The original illustrative model used a 3–5 year horizon and an 80/20 initial/follow-on reserve, with follow-on deployment conditional on stronger evidence rather than mechanical averaging down. This is a historical research assumption, not personal holdings or a trade recommendation.

## Evidence
Prior memo referenced Nature Biotechnology, npj Drug Discovery, Merck and supplier company materials. Exact article links and original tables were not recovered in this migration. Consult primary literature, https://clinicaltrials.gov/ and https://www.sec.gov/edgar/search/ for future updates.

## September–December evidence updates

Historical discussion leads; not independently reverified.

- September: Agilent (A) synthesis and analytical QC; Repligen (RGEN) bioprocessing; Maravai (MRVI) RNA inputs; Bruker (BRKR) characterization. Monitor clinical translation and GMP utilization, not just design activity.
- October: AI-designed RNA delivery and autonomous wet-lab research; Seattle AI BioDesign initiative. Delivery efficiency may reduce RNA volume per patient. Distinguish academic results from supplier orders.
- November: Biohub virtual biology data generation, Pinal protein design, agentic aptamer discovery. Experimental throughput and measurement intensity are potential bottlenecks; funded research is not supplier revenue.
- December: AutoDNA (https://www.nature.com/articles/s41586-026-11228-6) reportedly coordinates 20+ instrument types; Danaher–Microsoft agentic laboratory collaboration is a strategic signal, not independent commercial ROI evidence. DHR research priority increases; WAT enters analytical QC research universe. BRKR and A remain characterization and analytical candidates; TMO broad laboratory infrastructure; RGEN and MRVI require manufacturing demand validation.

## Invalidation tracker
- DHR: external adoption, recurring revenue and net consumables demand; automation may reduce instrument purchases.
- WAT/A/BRKR/TMO: project growth and measurement intensity must outweigh efficiency gains; verify orders and margins.
- RGEN: clinical manufacturing demand, utilization and acquisition integration.
- MRVI: RNA program progression, GMP utilization, cash flow and financing risk.

Cross-disciplinary materials and AI infrastructure evidence: [AI capacity research](../ai-venture/ai-capacity-2026.md). No personal holdings, target weights or verified valuation conclusions.

## December 11, 2026 — source verification and update

Verification pass over `evidence.csv` and the named scientific items. A web-fetch tool was present but every primary host (nature.com, arxiv.org, biohub.org, sec.gov, company IR domains) was blocked by this session's network settings, so figures were confirmed through web-search extractions of the primary sources and news/trade coverage; primary URLs/DOIs are recorded even where the page could not be opened directly. Nothing is marked verified from memory.

### Ledger outcomes (original 11 rows)

| Outcome | Count | Rows |
|---|---|---|
| primary-extract | 6 | AI BioDesign $95M; Pinal 1.7x titer; Aptamer 4,400 constructs; Aptamer 42.1% R3 hit rate; AutoDNA >20 instruments; AutoDNA >11,000 operations |
| secondary-only | 4 | ART 950 agents; Biohub $1.8B; DHR 83% time reduction; DHR 68% step reduction |
| contradicted | 1 | AutoDNA 3.2x "concurrent execution speedup" |
| not-found | 0 | — |

(Ten new Q3/Q4-2026 earnings rows were also added — see below — all primary-source URLs; 7 primary-extract, 2 DHR secondary-only transcript, plus a guidance row.)

### Corrections and contradictions
- **AutoDNA concurrent-execution speedup 3.2x → corrected to ~3x, `contradicted`.** The 3.2x figure traces to a single secondary article. The arXiv preprint (2507.02379) and the project page state ~3x (3-fold) throughput, and frame it as a gain from real-time status-aware scheduling in multi-user shared-resource settings — a scheduling/throughput result, not a 3.2x concurrent-execution speedup. The exact Nature number could not be read directly.
- **ART "discovery" is narrower than a new editing system.** This is Anthropic's autonomous-agent work ("array-associated reverse transcriptases"). The RT enzyme was already known; the novel element is an upstream non-coding tandem-repeat array. One published review reports the autonomous discovery was not reproducible across ten replicate campaigns with the same harness, and the preprint shows no gene-editing application. Treat the "second CRISPR" framing as unsupported; the thesis file already flags ART as early functional uncertainty, which the evidence confirms.
- **Biohub $1.8B is an aggregate, not new cash.** Announced 2026-10-07; the $1.8B mixes funding, data, compute and existing resources (founding $500M in April 2026; DeepMind/Isomorphic/Meta ~$300M; DOE >$500M over five years). Caveat retained.
- **DHR 83%/68%** are company-disclosed upper bounds from Danaher's *preliminary internal testing* on a single Leica microscope workflow (novice users), relayed via PR/trade press — not independently verified. Kept at E3, `secondary-only`.
- No event dates required correction; AutoDNA (Nature online 2026-11-04) derives from a July-2025 arXiv preprint, now noted in the caveat.

### New developments, Oct–Dec 2026 (verified primary where linked)
- **Danaher–Microsoft** agentic-lab platform (Azure + Microsoft Foundry), announced 2026-11-20; first commercial app = Molecular Devices MetaXpress Acquire AI Assistant (2026), more agent-enabled instruments planned 2027. Follows an October NVIDIA collaboration. Strategic signal; no disclosed AI-lab revenue. [fiercebiotech](https://www.fiercebiotech.com/medtech/danaher-teams-microsoft-boost-experimental-execution)
- **Earnings (recurring-demand / bottleneck read):**
  - DHR Q3-26: core +3% (+5.5% ex-respiratory); bioprocessing orders mid-teens, upstream consumables/resins strong; EPS guide raised. [transcript](https://www.fool.com/earnings/call-transcripts/2026/10/21/danaher-dhr-q3-2026-earnings-call-transcript/)
  - A Q4-FY26: revenue $2.04B (+8.3% core); FY27 guide 5–7% core — a deceleration from 6.6% FY26, macro caution. [SEC 8-K](https://www.sec.gov/Archives/edgar/data/0001090872/000109087226000082/exhibit991-q426pressrelease.htm)
  - BRKR Q3-26: revenue $874.0M, organic +0.7%, BSI organic −0.4%, $174.5M goodwill impairment, GAAP loss $(0.81); FY26 guide reaffirmed, bookings/backlog mid-single-digit, FY27 acceleration expected. [BRKR IR](https://ir.bruker.com/press-releases/press-release-details/2026/Bruker-Reports-Third-Quarter-2026-Financial-Results/default.aspx)
  - TMO Q3-26: revenue $12.14B, organic +6%, FY guide raised; Q4 organic guided 4%. [SEC 8-K](https://www.sec.gov/Archives/edgar/data/0000097745/000009774526000173/q32026earnings8kex99_1.htm)
  - RGEN Q3-26: record $209M, organic +12.5%, guide raised; highest Q3 capital-equipment order intake since 2021 → 2027 equipment tailwind; BioLife closed 2026-10-06. [SEC 8-K](https://www.sec.gov/Archives/edgar/data/0000730272/000162828026067405/rgen-20261027xexx991.htm)
  - MRVI Q3-26: revenue $45.9M, net loss $(24.0)M, guide raised; mRNA product rev +28%; 4 Discovery mRNA customers moved to clinical-stage GMP. [SEC 8-K](https://www.sec.gov/Archives/edgar/data/0001823239/000182323926000065/exhibit991-q32026.htm)
  - WAT Q3-26: revenue $1.767B, organic +10% cc, guide raised; results now include acquired BD Biosciences & Diagnostic Solutions (~$896M of quarter) — integration/comparability risk. [WAT PR](https://www.prnewswire.com/news-releases/waters-corporation-nyse-wat-reports-third-quarter-2026-financial-results-302927138.html)

### Counterevidence
- **Academic/government demand still contracting.** Across Q3-26 reports, peers named NIH funding as a headwind (Bio-Rad cited ~15% YoY NIH decline; 10x Genomics cited substantially fewer FY26 new awards under multi-year up-front funding policy). NIH is on a continuing resolution at FY26 levels through 2026-12-11; FY27 unresolved, with a proposed ~$5B cut and a 15% indirect-cost cap. This is the main drag on instrument/characterization demand (BRKR softness is consistent). [genomeweb](https://www.genomeweb.com/research-funding/nih-funding-cut-40-percent-trump-admins-fy2026-budget-proposal)
- **Efficiency as a double-edged signal.** The verified AI results point both ways: AutoDNA parallelism and aptamer lab-in-the-loop *raise* experiments/throughput (supports measurement-intensity thesis), while Danaher's 83%/68% (fewer steps per experiment), Pinal (fewer experiments per successful design) and STV RNA delivery (potentially lower payload per patient) could *reduce* consumable/instrument intensity per project. Net effect unresolved; this is the thesis's central falsification axis.
- **Offset.** Pharma/biotech demand recovering (DHR mid-teens bioprocessing orders, RGEN record orders, record CRO bookings at IQVIA/ICON per trade coverage). Broad biotech-financing weakness was not separately verified here.

### Full-read pass (2026-12-11, later the same day)

arxiv.org was opened directly. The aptamer preprint (arXiv 2610.24806) was read in full and both ledger rows are now `verified-primary`: 4,405 sequenced constructs, and a round-3 hit rate of 42.1% (131/311) on alpha-thrombin only. The AutoDNA preprint (arXiv 2507.02379v1) was read in full: it states a 3-fold throughput gain in multi-user scheduling and more than 9,300 hardware steps, so the 11,000-operation figure depends on the Nature version. nature.com could not be opened (its sign-in host is not allowed) and sec.gov refuses clients that do not declare a contact address, so every other `primary-extract` row is unchanged.

### SEC filing check (2026-12-11)

sec.gov was opened directly with `scripts/check_sec_sources.py`. All 5 ledger rows that cite a sec.gov filing were confirmed against the filing text and are now `verified-primary`; no figure was contradicted. This was a targeted check of each cited figure and its surrounding passage, not a cover-to-cover read. The Agilent guidance midpoint is our arithmetic on the printed 5.0%-7.0% core range. The Thermo Fisher release gives no guidance, and the Repligen release has no order-intake or product-line growth figures, so those caveat details still rest on call coverage. Each row's caveat records what was confirmed and what is not in the filing.

## 2026-12-19 · Cash conversion and the BioLife hurdle

Keep DHR and RGEN in diligence for different reasons. Check recurring cash generation at DHR and the post-close return on consideration at RGEN. Monitor MRVI for dilution and debt service. [Review, counterevidence and next tests](2026-12-19.md).
