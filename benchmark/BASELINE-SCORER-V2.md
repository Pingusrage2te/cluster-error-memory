# Baseline-Wertung v2 – Prüfbefund 2026-12-17

## Befund
- `baseline-tasks.json`: 31 von 34 `check_regex` ohne Anker, überwiegend reine Anwesenheitsprüfung (z. B. `FEHLER`, `nicht`, `def parse_csv`, `\$COUNT\$`).
- Folge: falsche PASS möglich, im GPT-Lauf belegt bei Aufgabe 32 (Markup `§RRot§!` statt `§RRed§!`) und Aufgabe 28 (abgeschnittenes `parse_csv`).
- GPT-Fehleranalyse zusätzlich nummerierungsverschoben: gemeldet „Nominal-7 / Nominal-10“, tatsächlich Aufgabe 8 (Regex-Wortfolge, inhaltlich korrekt) und Aufgabe 11 (`Anna` statt Clara). „Stress-3“ = Aufgabe 16.

## Erstellt
- `baseline-scorer-v2.py`: deterministischer Zusatzprüfer für alle 34 Aufgaben, Eingabe JSON-Liste mit 34 Antworten.
- Exakt: Nur-Wert-Aufgaben, Klassifikationsfolgen 18/26, Zahlenliste 31, JSON 12, Markup-Token 32.
- Invarianten: Übersetzungen 13/14/19/20 (12 Zeitstempel, 12 URLs, 12× `@Wiki Admin`, Negationen), `key=value` 27 (20 Schlüssel + Negation).
- Coding 3/15/21/22/28/33: Syntaxprüfung per `ast.parse`, geforderte Definition/Klasse, Tests bzw. `return`; keine Codeausführung.
- Selbsttest 12/12: bekannte Fehlerfälle (`TEST`, `Anna`, `§RRot§!`, abgeschnittenes `parse_csv`, verkürzte Klassifikation, Coding ohne Tests) fallen durch, korrigierte Varianten bestehen.

## Grenze
- Semantische Qualität (Übersetzungsgüte, Analyse) prüft der Zusatzprüfer nicht; dafür bleibt getrennte Bewertung nötig.
- Nicht ins öffentliche Repo übernommen. Entscheidung ausstehend.
