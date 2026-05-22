# 🏆 OEKOLOPOLY SOVEREIGN CHAMPION — PROJEKTSTATUS-BERICHT
### Von Nasuta-Baseline zu autonomem Multi-Klon-Forschungssystem
*Stand: 21. Mai 2026 — 14:45 Uhr*

---

## I. DAS PROJEKT — ÜBERBLICK

**Oekolopoly** ist eine kybernetische Simulation (Brettspiel-Nachbau als Gymnasium-Environment `OekoEnv`).
Ein RL-Agent soll das Ökosystem über **30 Runden** stabil halten ohne dass eine der 5 Failure-Conditions eintritt.

### Die 5 Todesursachen
| Bedingung | Variable | Grenzwert |
|---|---|---|
| Ökologischer Kollaps | V5 (Umweltbelastung) | > 37 |
| Revolution / Anarchie | V7 (Politik) | < -10 |
| Überbevölkerung | V6 (Bevölkerung) | > 60 |
| Aussterben | V6 (Bevölkerung) | < 13 |
| Handlungsunfähigkeit | V8 (AP) | < 1 |

### Der State-Vektor (10 Dimensionen)
```
V = [V0:Sanierung, V1:Produktion, V2:Aufklärung, V3:Lebensqualität,
     V4:Vermehrungsrate, V5:Umweltbelastung, V6:Bevölkerung,
     V7:Politik, V8:AP, V9:Runde]
```

### Der Aktionsraum (6 Dimensionen)
```
A = [Sanierung, Produktion, Aufklärung, Lebensqualität,
     Bevölkerungswachstum, Bevölkerungswachstum_Extra]
```
> **Wichtig:** `env.step()` erwartet **absolute Werte**, nicht Deltas.
> Die Engine subtrahiert intern `Amin = [0, -28, 0, 0, 0, -5]`.
> → Um Produktion konstant zu halten: `A[1] = 28` übergeben.

### Der Pre-Crash Startzustand (unser Hauptproblem)
```
[12, 28, 15, 8, 20, 10, 20, 8, 14, 34]
       ↑         ↑        ↑
  Prod=28    QoL<8    Pol<10   AP=34, Runde 14
```
**Ziel:** Von hier aus Runde 30 erreichen — das Nasuta-Modell versagt genau hier.

---

## II. DAS NASUTA-MODELL — DIE BASELINE

`brain/sota_recurrent_champion.zip` — **30.5 MB**

| Eigenschaft | Details |
|---|---|
| Algorithmus | RecurrentPPO (SB3-Contrib, LSTM-Policy) |
| Planner | SovereignMCTS, 100–500 Rollouts/Zug, D=8 |
| Guardian | SovereignGuardian (Symbolic Safety Layer) |
| Stärke | Überlebt Normal-Starts zuverlässig |
| **Schwäche** | **Politics-Kollaps**: V7 fällt auf -11 in Runde 2 |
| **Schwäche** | Keine Krisenresistenz beim Pre-Crash-Start |
| Repo-Referenz | `Oekolopoly_Sovereign_Final/reference_nasuta_gymcts/` |

### Das Strategische Paradoxon (Nasutas Erbkrankheit)
Die KI investiert in Runde 0 massiv in **Sanierung** (A[0] hoch).
Das ist ökologisch gut — aber politisch fatal:
- Keine Mittel mehr für Produktion (V1) und Lebensqualität (V3)
- V7 (Politik) stürzt ins Bodenlose → Game Over in Runde 2

**Fehlermeldung:** `Politics too low: -11 out of allowed range (-10, ..., 37)`

---

## III. UNSERE ARCHITEKTUR — 3-LAYER NEURO-SYMBOLIC HYBRID

```
┌─────────────────────────────────────────────────────────────┐
│            SOVEREIGN CHAMPION ARCHITECTURE                   │
├─────────────────────────────────────────────────────────────┤
│  Layer 1: NEURAL INTUITION                                   │
│  └── RecurrentPPO (LSTM) → "Erste Eingebung" des Zuges      │
│                                                              │
│  Layer 2: SYMBOLIC GUARDIAN ("Humanity Protocol")            │
│  └── SovereignGuardian → Blockiert suizidale Züge           │
│       Filtert extreme Ausreißer, glättet AP-Verteilung       │
│                                                              │
│  Layer 3: DEEP THINKING PLANNER                              │
│  └── SovereignMCTS → 100–500 Rollouts, UCT-basiert          │
│       Simuliert 5–10 Runden voraus, prüft Kollaps-Risiko    │
└─────────────────────────────────────────────────────────────┘
```

**Quellcode-Struktur:**
```
src/
├── oekolopoly_gui.py       (70 KB) — Haupt-GUI + SovereignGuardian
├── mcts_planner.py          (9 KB) — SovereignMCTS Klasse
├── SOVEREIGN_JULES_TESTER.py (8 KB) — Benchmark-Tool
├── wrappers.py             (21 KB) — Gym-Wrapper + ActionMasker
├── translator.py           (26 KB) — State→Human-Readable
└── oeko_core/              — Ökolopoly Core Engine
```

---

## IV. UNSERE EIGENENTWICKLUNGEN — DIE 8 FORSCHUNGSKLONE

Wir haben **8 autonome Jules-Remote-Agenten** parallel gestartet, die das Nasuta-System in spezifischen Dimensionen erweitern:

---

### 🔭 EVO-1 — Deep Rollout
**Repo:** `Dtunder/Nasuta_Evo_1_DeepRollout`
**Session:** `16932217682805168042`
**Forschungsfrage:** Cognitive Event Horizon — ist D=9 besser als D=8?

| Was wir ändern | vs. Nasuta |
|---|---|
| MCTS-Tiefe | D=8 → **D=9** |
| Benchmark | 1.000-Episode statistische Validierung |
| Output | `stability_distribution.md` (Konvergenzraten) |

**Status:** `Awaiting Plan Approval` — Plan genehmigt ✅

---

### 🎁 EVO-2 — Reward Shaper
**Repo:** `Dtunder/new2`
**Session:** `14929115082278669655`
**Forschungsfrage:** Wie bekommt der Agent ein besseres Lern-Signal?

| Was wir ändern | vs. Nasuta |
|---|---|
| Reward-Funktion | Neuer `SovereignSurvivalRewardWrapper` |
| Politik-Penalty | -500 bei Frühkollaps (V7 < -5) |
| Ziel | Stabilitätsscore > 25.00 |
| Output | `reward_shaping_eval.md` |

**Status:** `Failed` → Recovery gesendet → neu `Planning` ⚠️

---

### 🛡️ EVO-3 — Action Masker
**Repo:** `Dtunder/new3`
**Session:** `15104607161662836611`
**Forschungsfrage:** Wie eliminieren wir invalide Aktionen strukturell?

| Was wir ändern | vs. Nasuta |
|---|---|
| Aktionsraum | Dynamische Maskierung in `wrappers.py` |
| AP-Schutz | Verhindert AP-Overflow mathematisch |
| Umwelt-Schutz | Verhindert V5 > 37 durch Action-Filter |
| Stresstest | 0.00% Termination über **10.000 Episoden** |
| Output | `masking_stress_test.txt` |

**Status:** `Awaiting Plan Approval` — Plan genehmigt ✅

---

### ⚙️ EVO-4 — HyperTuner
**Repo:** `Dtunder/new4`
**Session:** `3831998356443104784`
**Forschungsfrage:** Sind Nasutas Hyperparameter optimal?

| Was wir ändern | vs. Nasuta |
|---|---|
| Tuning-System | Optuna automatische Suche |
| Fokus | `ent_coef` (Exploration-Entropie) |
| Robustheit | Training unter 10% Gaußschem Schockrauschen |
| Ziel | Depth-15 MCTS-Resilienz beweisen |
| Output | `hypertuning_results.md` |

**Status:** `Unknown` ⚠️ (VM möglicherweise steckengeblieben)

---

### 📚 EVO-5 — Curriculum
**Repo:** `Dtunder/new5`
**Session:** `1994036948593390736`
**Forschungsfrage:** Können wir den Agenten rückwärts vom Late-Game trainieren?

| Was wir ändern | vs. Nasuta |
|---|---|
| Trainingsphase 1 | Start bei Runde 25 (Late-Game-Mastery) |
| Trainingsphase 2 | Start bei Runde 10 (Mid-Game) |
| Trainingsphase 3 | Start bei Runde 0 (Vollständiges Spiel) |
| Penalty-System | `CrisisRewardWrapper`: -100/-500 bei Frühkollaps |
| Output | `curriculum_validation.md` (100% Survival) |

**Status:** `Awaiting Plan Approval` — Plan genehmigt ✅

---

### 🧩 EVO-6 — Ensemble
**Repo:** `Dtunder/new6`
**Session:** `12679385423365520892`
**Forschungsfrage:** Verbessert Konsensus-Voting die Robustheit?

| Was wir ändern | vs. Nasuta |
|---|---|
| Modell-Anzahl | 1 Modell → **3 unabhängige Seeds** |
| Value-Prediction | Single-Output → **Median-Voting** |
| MCTS-Integration | Neuer `EnsembleEvaluator` in `mcts_planner.py` |
| Vergleich | Ensemble vs. Single über 50 Testläufe |
| Output | `ensemble_vs_single.md` |

**Status:** `Awaiting Plan Approval` — Plan genehmigt ✅

---

### 🔍 EVO-7 — Pure XAI
**Repo:** `Dtunder/new7`
**Session:** `6480222244263438241`
**Forschungsfrage:** Warum trifft das Modell welche Entscheidungen?

| Was wir ändern | vs. Nasuta |
|---|---|
| Neues Modul | `src/xai_logger.py` — Delta-Analyse |
| Neues Modul | `src/xai_runner.py` — Narrative Generator |
| Output-Format | "The Minority Report" — menschlich lesbar |
| Belastungstest | 100 Szenarien Konsistenz-Prüfung |
| Output | `logs/xai_game_log.txt` |

**Status:** `Awaiting Plan Approval` — Plan genehmigt ✅

---

### 👑 CLONE-2 — Sovereign Champion (Hauptlinie)
**Repo:** `Dtunder/Oekolopoly_Sovereign_Final`
**Session:** `2549274386656210417`
**Mission:** Das Hauptproblem lösen — Politics-Kollaps verhindern

**3-stufiger Trainingsplan:**
```
Schritt 1: train_crisis_savior.py
           → Startet aus Pre-Crash-State
           → Speichert: brain/crisis_savior.zip

Schritt 2: train_baseline.py
           → Standard-Normalstart-Training
           → Speichert: brain/baseline_model.zip

Schritt 3: crisis_recovery_test.py
           → Vergleichsevaluierung beider Modelle
           → Output: logs/gumbel_burn_report.txt
           → Ziel: Stabilitätsscore > 0, Überleben bis Runde 30
```

**Status:** `Planning` — Plan-Bestätigung gesendet ✅

---

## V. DER AUTONOME COORDINATOR

Um alle 8 Klone zu managen ohne manuell einzugreifen:

**Datei:** `C:\Users\user\.gemini\antigravity-ide\scratch\jules_coordinator.py`

```
Workflow:
  jules remote list --session
         ↓
  Status-Parsing (inkl. verkürzte CLI-Strings)
         ↓
  Awaiting Plan Approval? → Auto-Approve senden
  Awaiting User Feedback?  → Validierungs-Prompt senden
  Failed?                  → Recovery-Prompt senden
         ↓
  replied_sessions.json (Idempotenz — kein Doppel-Reply)
```

**Manuelle Ausführung:**
```powershell
cd C:\Users\user\.gemini\antigravity-ide\scratch
python jules_coordinator.py
```

---

## VI. AKTUELLER GESAMT-STATUS (21.05.2026 — 14:45 Uhr)

| Klon | Session ID | Letzter Status | Output-Datei |
|---|---|---|---|
| EVO-1 Deep Rollout | `16932217682805168042` | 🟡 Plan approved | `stability_distribution.md` |
| EVO-2 Reward Shaper | `14929115082278669655` | 🟠 Planning (Fail→Recovery) | `reward_shaping_eval.md` |
| EVO-3 Action Masker | `15104607161662836611` | 🟡 Plan approved | `masking_stress_test.txt` |
| EVO-4 HyperTuner | `3831998356443104784` | ⚠️ Unknown | `hypertuning_results.md` |
| EVO-5 Curriculum | `1994036948593390736` | 🟡 Plan approved | `curriculum_validation.md` |
| EVO-6 Ensemble | `12679385423365520892` | 🟡 Plan approved | `ensemble_vs_single.md` |
| EVO-7 Pure XAI | `6480222244263438241` | 🟡 Plan approved | `logs/xai_game_log.txt` |
| CLONE-2 Sovereign | `2549274386656210417` | 🟠 Planning→Bestätigt | `logs/gumbel_burn_report.txt` |

### Beantwortet (Redundante Sessions)
| Session ID | Repo | Aktion |
|---|---|---|
| `1057228041057963308` | `Dtunder/new5` | ✅ Curriculum-Validierung (50 Episoden) |
| `1759999397087501717` | `Dtunder/new4` | ✅ Optuna Best-Params Training |
| `16992356958922664412` | `Dtunder/new6` | ✅ Ensemble vs. Single Vergleich |

---

## VII. WORKSPACE-STRUKTUR (Lokal)

```
G:\Meine Ablage\Antigravity\SOVEREIGN_CHAMPION_WORKSPACE\
├── Clone_1\                          — Klon 1 (archiviert)
├── Clone_2\                          — Klon 2 (archiviert)
├── Clone_3\                          — Klon 3 (archiviert)
├── Clone_4\                          — Klon 4 (archiviert)
├── Oekolopoly_Sovereign_Final\       ← HAUPTLINIE (CLONE-2 Basis)
│   ├── src/
│   │   ├── oekolopoly_gui.py         (70 KB)
│   │   ├── mcts_planner.py           (9 KB)
│   │   ├── SOVEREIGN_JULES_TESTER.py (8 KB)
│   │   ├── wrappers.py               (21 KB)
│   │   ├── translator.py             (26 KB)
│   │   └── oeko_core/                — Core Engine
│   ├── brain/
│   │   └── sota_recurrent_champion.zip  (30.5 MB) ← NASUTA-MODELL
│   ├── reference_nasuta_gymcts/      — Nasuta Legacy Code
│   └── docs/                         (leer — für Berichte)
└── Oekolopoly_Sovereign_Final_Jules_Clone_5\  — Klon 5
```

---

## VIII. NÄCHSTE SCHRITTE

1. **EVO-4 prüfen** — Session `3831998356443104784` auf Unknown → Browser-Check
2. **Coordinator regelmäßig ausführen** — `python jules_coordinator.py`
3. **Ergebnisse zusammenführen** — Repos pullen wenn Klone Completed sind
4. **Final-Integration** — Beste Teilsysteme kombinieren:
   - EVO-3 (Action Masker) + EVO-2 (Reward Shaper) + EVO-5 (Curriculum) → neuer Champion
5. **SOVEREIGN_STRATEGY_ROADMAP_v2** — Spreadsheet mit finalem Score aktualisieren

---

### ⚠️ Constraints (unveränderlich)
- **Keine neuen Sessions** — Max. 8 aktive VMs
- **Keine Mock-Daten** — Alle Tests müssen echte Simulationen sein
- **SOVEREIGN_JULES_TESTER.py darf nicht verändert werden** — Bleibt Diagnose-Tool
- **Import-Struktur `oeko_core.env` darf nicht gebrochen werden**

---
*Bericht erstellt von Antigravity IDE — Autonomous Coordinator v1.0*
*Gespeichert: G:\Meine Ablage\Antigravity\SOVEREIGN_CHAMPION_WORKSPACE\PROJEKT_BERICHT_2026-05-21.md*
