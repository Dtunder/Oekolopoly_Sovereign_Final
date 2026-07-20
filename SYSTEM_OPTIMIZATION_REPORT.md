# 🏆 SYSTEM_OPTIMIZATION_REPORT
## Handoff & Optimierungsbericht für "Oekolopoly Sovereign Champion"

---

## 1. Einleitung und Situationsanalyse
Im Rahmen der Systemoptimierung wurden die Verzeichnisse `agent_skills/` und `obsidian_notes/` zur Analyse angefordert. Eine Überprüfung des aktuellen Repositories hat ergeben, dass diese Verzeichnisse (noch) **nicht existieren**.

Um dennoch den strategischen Anforderungen (Modul B) gerecht zu werden und die 30-Runden-Barriere zu durchbrechen, entwirft dieser Bericht ein detailliertes konzeptionelles Setup zur Modularisierung der Agenten-Skills und zur Etablierung eines Obsidian-gestützten Review-Prozesses.

---

## 2. Konzept: Modularisierung der Agenten-Skills (`agent_skills/`)
Die aktuelle 3-Layer Hybrid-Architektur (Neuro-Symbolisch) in `src/` ist funktional, jedoch stark gekoppelt. Um das kritische Problem des **"Politik-Kollaps" (V7 < -10 in Runde 2)** zu lösen, wird eine Entkopplung in dedizierte Skill-Module unter einem neuen Verzeichnis `agent_skills/` vorgeschlagen.

### 2.1. Vorgeschlagene Struktur
*   **`skill_intuition.py` (PPO-Layer):**
    Kapselt das vortrainierte `RecurrentPPO`-Modell (`brain/sota_recurrent_champion.zip`). Die einzige Verantwortung ist die Mustererkennung im 10-dimensionalen State-Vektor (V0-V9) und die Bereitstellung eines "First-Guess" (Raw Action).
*   **`skill_guardian.py` (Symbolic Layer):**
    Extraktion des "Humanity Protocols" (aktuell in `oekolopoly_gui.py`). Dies fungiert als deterministische Middleware. Hier müssen erweiterte Regel-Sets (`safeguards`) implementiert werden:
    *   *Rule A (Anti-Sanierungs-Spike):* Deckelung der maximalen Investition in Sanierung (V0) in den ersten 5 Runden, um finanzielle Mittel für Produktion (V1) und Lebensqualität (V3) zu sichern, was die Politik (V7) stabil hält.
*   **`skill_planner.py` (MCTS-Layer):**
    Auslagerung der Monte-Carlo-Tree-Search (`SovereignMCTS`). Dieser Skill nutzt die vom Guardian gefilterten, sicheren Aktionen, um 100-500 Züge in die Zukunft zu simulieren. Hier sollten die Heuristiken (UCT-Werte) aus dem Legacy-Code (`reference_nasuta_gymcts/`) integriert werden, um kurzfristige politische Drops stärker abzustrafen.

### 2.2. Die Interaktions-Pipeline (Orchestrierung)
Ein zentraler Controller (`agent_core.py`) steuert den Informationsfluss:
1. `State` $\rightarrow$ `skill_intuition` $\rightarrow$ `Raw_Action`
2. `Raw_Action` + `State` $\rightarrow$ `skill_guardian` $\rightarrow$ `Safe_Action_Subspace`
3. `Safe_Action_Subspace` + `State` $\rightarrow$ `skill_planner` $\rightarrow$ `Optimal_Action`

---

## 3. Konzept: Obsidian-Review-Setup (`obsidian_notes/`)
Das "Oekolopoly"-Kybernetik-System ist hochkomplex (Feedback-Loops). Um Forschungsansätze systematisch zu dokumentieren und zu evaluieren, wird die Anlage eines Obsidian-Vaults direkt im Repository empfohlen.

### 3.1. Vorgeschlagene Vault-Struktur
*   **`01_Experiments/`**: Markdown-Logs jedes Trainings-/Testlaufs. (Beispiel: `Exp_042_MCTS_UCT_Tuning.md`). Verknüpft spezifische Hyperparameter mit den Ergebnissen.
*   **`02_Knowledge_Base/`**: Dokumentation der Engine-Kybernetik. (Beispiel: `Dynamics_of_V7_Politics.md` - Erklärt mathematisch, warum eine hohe Investition in V0 die Politik V7 senkt).
*   **`03_Architecture/`**: Dokumentation der `agent_skills/` Schnittstellen.

### 3.2. Automatisierte Review-Schleife
Das Test-Skript (`SOVEREIGN_JULES_TESTER.py`) sollte erweitert werden, sodass es nach Abschluss automatisch einen standardisierten Markdown-Report im Ordner `obsidian_notes/01_Experiments/` ablegt.
*   **Vorteil:** Die Graphen-Ansicht (Backlinks) in Obsidian ermöglicht es, Muster zu erkennen (z.B. "Jedes Mal, wenn Guardian-Rule A deaktiviert war, trat Failure-State V7 < -10 ein").

---

## 4. Konkrete Optimierungs-Schritte (Handoff)

Um die aktuelle strategische Schwäche der KI zu beheben, müssen folgende Schritte chronologisch im Code umgesetzt werden:

### Phase 1: Vorbereitung & Strukturierung
1.  Erstellen der Verzeichnisse `agent_skills/` und `obsidian_notes/`.
2.  Refactoring der bestehenden Logik aus `oekolopoly_gui.py` und `mcts_planner.py` in die neuen Skill-Module.

### Phase 2: Engine & Reward-Shaping (Ursachenbekämpfung)
1.  **Analyse von `oeko_core/env/oeko_env.py`**: Identifikation der mathematischen Zusammenhänge, die bei übermäßiger Sanierung zu Politik-Verlust führen.
2.  **Anpassung des Rewards**: Implementierung einer harten asymmetrischen Penalty für das Absinken von V7. Die KI muss extrem negativ belohnt werden, wenn V7 unter 0 fällt, um proaktiv gegenzusteuern, bevor V7 < -10 erreicht wird.

### Phase 3: Guardian Tuning
1.  Implementierung einer "Smooth-Investment" Regel im `skill_guardian`: In Runde 0-5 darf die Differenz zwischen Sanierungs-Investment und Produktions-Investment einen Schwellenwert X nicht überschreiten, um das politische Gleichgewicht nicht zu stören.

### Phase 4: Test & Evaluierung
1.  Durchlauf des `SOVEREIGN_JULES_TESTER.py` (mit UTF-8 Modus).
2.  Überprüfung, ob das System den `Average Stability Score > 0` erreicht und die 30 Runden-Marke durchbricht, ohne bei V7 < -10 auszufallen.

---
*Dieser Bericht dient als strategische Vorlage (Modul B) zur Restrukturierung und Lösung des Politik-Kollapses.*