<p align="center">
  <a href="https://github.com/lupaxa-after-hours">
    <img src="https://raw.githubusercontent.com/the-lupaxa-project/brand-assets/master/logos/organisations/after-hours/readme-logo.png" alt="After Hours" />
  </a>
</p>

<h1 align="center">Over Engineer</h1>

<p align="center">Enterprise solutions to problems you don't have.</p>

`over-engineer` is an offline command-line tool and Python library. It turns a small problem into a deliberately disproportionate enterprise architecture, and it can also read an existing project without running it.

The PyPI name is `lupaxa-over-engineer`. The import path is `lupaxa.over_engineer`. The console script is `over-engineer`.

> **Note:** Architectures, costs, staffing plans, and schedules from the generator are fictional satire.
> They are not professional recommendations.
> Analysis reports measurements separately from that commentary.
> The same seed produces the same proposal.

## What it Does

- Interprets a plain-language problem, or picks one of the built-in examples.
- Generates names, services, technologies, infrastructure, a team, a budget, phases, scope creep, risks, technical debt, decisions, and optional corporate documents.
- Draws the same architecture as Mermaid, DOT, PlantUML, or text.
- Scores the satire from 0 to 100.
- Analyses a real tree read-only, with thresholds suitable for CI.

Generation does not call a network. An AI provider runs only when you pass `--ai`.

## Install

Requires Python 3.11 to 3.15.

```bash
pip install lupaxa-over-engineer
```

From a checkout:

```bash
pip install -e ".[dev]"
```

## Quick Start

```bash
over-engineer "Add two numbers together" --level 3 --style enterprise --seed 7
over-engineer random --seed 7
over-engineer analyse .
over-engineer styles
over-engineer examples
```

A problem written without a command is treated as `generate`. `over-engineer --help` lists the commands. `over-engineer --version` prints the version.

## Examples

Combine two styles, fix the size of the estate, and save JSON:

```bash
over-engineer generate "Keep a list of packed lunches" \
  --level contractor \
  --style government \
  --style legacy \
  --services 10 \
  --team 18 \
  --currency GBP \
  --seed 7 \
  --format json \
  --output proposal.json
```

See how the sentence was read, then draw the same proposal:

```bash
over-engineer "Remind me to water one plant" --seed 3 --verbose
over-engineer diagram "Remind me to water one plant" --seed 3 --diagram-format text
over-engineer diagram --input proposal.json --diagram-format mermaid --direction LR
```

Require one technology, drop another, and ask for two documents:

```bash
over-engineer "Rename a single file" \
  --style enterprise \
  --require-tech COBOL \
  --exclude-tech Java \
  --document business-case \
  --document architecture \
  --seed 2
```

`--complete` writes every corporate document. `--naming programme` forces that naming style. Repeat `--style` to combine styles. When `--style` is present it replaces the styles in the configuration file.

Compare two saved results, and fail a CI job when an analysis scores too high:

```bash
over-engineer compare left.json right.json --format json
over-engineer analyse . --purpose "add two numbers" --scale "one function" --fail-over 40
over-engineer score proposal.json
over-engineer score . --professional --fail-over 40
```

`score` reads a proposal JSON file when the path ends in `.json` and contains a score. Any other path is analysed.

Check a configuration file before using it:

```bash
over-engineer validate over-engineer.json
over-engineer random --seed 4 --problem-only
```

`--format` is `text`, `json`, `yaml`, `markdown`, `html`, or `csv`. `--output` writes that rendering to a file. `--no-colour` and `NO_COLOR` turn colour off. Colour is used only for text, and only when stdout is a terminal.

## Commands

| Command        | Purpose                                                 |
| -------------- | ------------------------------------------------------- |
| `generate`     | Build a satirical proposal.                             |
| `analyse`      | Read a project and report measurements.                 |
| `compare`      | Compare two saved JSON results.                         |
| `score`        | Print the score of a saved proposal, or analyse a path. |
| `diagram`      | Draw the architecture.                                  |
| `styles`       | List architectural styles.                              |
| `levels`       | List complexity levels.                                 |
| `technologies` | List the technology catalogue.                          |
| `examples`     | List built-in problems.                                 |
| `random`       | Generate a proposal for a random built-in problem.      |
| `validate`     | Check a configuration file.                             |

## Configuration File

Pass the file with `--config`, or give it to `validate`. A path ending in `.json` is JSON. Any other suffix is read as a small YAML subset: maps, lists of plain values, and comments. Put nested objects, such as custom styles, in JSON.

An explicit flag wins. The environment variables below override the file for level, style, currency, and seed. Everything else uses the file when the flag is absent.

```json
{
  "level": "architect",
  "styles": ["enterprise", "security"],
  "seed": 7,
  "services": 8,
  "team": 12,
  "creep": 3,
  "buzzword_density": 4,
  "currency": "GBP",
  "naming": "programme",
  "salary": 95000,
  "consultancy_day": 1800,
  "infra_unit": 400,
  "required_technologies": ["COBOL"],
  "excluded_technologies": ["Java"],
  "required_categories": ["gateway", "monitoring"],
  "excluded_categories": [],
  "documents": ["business-case", "architecture"],
  "complete": false,
  "buzzwords": ["steering committee"],
  "templates": ["{term} for {object}"],
  "custom_styles": [
    {
      "name": "cottage",
      "summary": "One shed, described as a platform.",
      "technologies": ["Python", "PostgreSQL"],
      "terms": ["allotment", "shed"],
      "roles": ["Shed Steward"],
      "protocols": ["REST"],
      "deployment": "on-premises",
      "cost_factor": 1.2,
      "redundant": false,
      "contradictions": []
    }
  ]
}
```

The same flat settings in YAML:

```yaml
level: architect
styles:
  - enterprise
  - security
seed: 7
currency: GBP
services: 8
team: 12
creep: 3
buzzword_density: 4
naming: programme
documents:
  - business-case
  - architecture
templates:
  - "{term} for {object}"
```

| Key                      | Default      | Meaning                                                                                          |
| ------------------------ | ------------ | ------------------------------------------------------------------------------------------------ |
| `level`                  | `3`          | Level name or rank.                                                                              |
| `styles`                 | `enterprise` | One style, or a list of styles to combine.                                                       |
| `seed`                   | unset        | Integer that makes generation repeatable.                                                        |
| `services`               | from level   | Exact service count.                                                                             |
| `team`                   | from level   | Exact headcount.                                                                                 |
| `creep`                  | `2`          | How many extra requirements to invent.                                                           |
| `buzzword_density`       | `2`          | How often jargon is repeated.                                                                    |
| `currency`               | `GBP`        | Label on the fictional amounts.                                                                  |
| `naming`                 | from style   | `platform`, `framework`, `service`, `ecosystem`, `initiative`, `programme`, or `transformation`. |
| `salary`                 | `95000`      | Fictional annual salary for a permanent role.                                                    |
| `consultancy_day`        | `1800`       | Fictional day rate for a contract role.                                                          |
| `infra_unit`             | `400`        | Fictional unit cost used for infrastructure.                                                     |
| `required_technologies`  | empty        | Names that must appear in the stack.                                                             |
| `excluded_technologies`  | empty        | Names that must not appear.                                                                      |
| `required_categories`    | empty        | Service categories that must appear.                                                             |
| `excluded_categories`    | empty        | Service categories that must not appear.                                                         |
| `documents`              | empty        | Corporate documents to write.                                                                    |
| `complete`               | `false`      | Write every document kind.                                                                       |
| `buzzwords`              | empty        | Extra phrases added to the house style.                                                          |
| `templates`              | empty        | Name templates. Fields are `term`, `object`, `project`, and `acronym`.                           |
| `custom_styles`          | empty        | Extra styles. Each one needs a `name`. Use JSON.                                                 |
| `model`                  | `llama3.2`   | Model name, used only with `--ai`.                                                               |
| `timeout`                | `30`         | AI request timeout in seconds, used only with `--ai`.                                            |

Service categories are `gateway`, `domain`, `orchestration`, `adapter`, `management`, and `monitoring`.

Document kinds are `executive-summary`, `business-case`, `architecture`, `rfp`, `sow`, `technical-requirements`, `nfr`, `governance`, `sla`, `readiness`, `compliance`, `stakeholder`, `procurement`, `agenda`, `status`, and `review`.

`validate` checks that styles, levels, and template fields are known, and it registers any `custom_styles` for that run.

The command-line names differ in three places: `--buzzwords` sets `buzzword_density`, `--services` sets `services`, and `--team` sets `team`.
`--require-tech`, `--exclude-tech`, `--require-category`, `--exclude-category`, and `--document` can be repeated.

## Environment Variables

| Variable                 | Setting                    |
| ------------------------ | -------------------------- |
| `OVER_ENGINEER_LEVEL`    | Complexity level           |
| `OVER_ENGINEER_STYLE`    | Comma-separated styles     |
| `OVER_ENGINEER_CURRENCY` | Currency code              |
| `OVER_ENGINEER_SEED`     | Random seed                |
| `NO_COLOR`               | Turn colour off            |

```bash
OVER_ENGINEER_LEVEL=5 OVER_ENGINEER_STYLE=legacy,security \
  over-engineer "Show today's date" --seed 1
```

## Levels and Styles

| Rank | Name         | Title                 |
| ---- | ------------ | --------------------- |
| 1    | `junior`     | Junior Developer      |
| 2    | `senior`     | Senior Developer      |
| 3    | `architect`  | Enterprise Architect  |
| 4    | `faang`      | FAANG Engineer        |
| 5    | `contractor` | Government Contractor |

Rank 3 is the default. A higher rank asks for more services, a larger team, and a longer schedule.

Built-in styles: `enterprise`, `startup`, `government`, `legacy`, `cloud-native`, `blockchain`, `ai-first`, `consultancy`, `open-source`, `academic`, `serverless`, `agile`, `devops`, and `security`.

`over-engineer levels` and `over-engineer styles` print the registered set, including styles added from the configuration file during that run.

## Analysis

`analyse` walks files and skips version-control metadata, virtual environments, dependency folders, build output, and caches.
It does not install dependencies, execute project code, or modify the tree.
A pattern is reported only when a measurement is above its threshold. `--professional` omits the satirical lines.

`--purpose` and `--scale` are recorded with the findings. They do not change the counts.
`--include` and `--exclude` are glob patterns, and each may be repeated.
`--suppress` drops a finding by its name. `--threshold name=value` replaces one default.

| Threshold        | Default |
| ---------------- | ------- |
| `dependencies`   | 40      |
| `files`          | 400     |
| `classes`        | 150     |
| `inheritance`    | 4       |
| `module_depth`   | 6       |
| `complexity`     | 20      |
| `configuration`  | 25      |
| `infrastructure` | 8       |
| `abstractions`   | 30      |
| `wrappers`       | 20      |
| `services`       | 12      |

```bash
over-engineer analyse ./src \
  --include "*.py" \
  --exclude "tests/*" \
  --threshold classes=10 \
  --suppress wrappers \
  --professional \
  --format json
```

## Diagrams

`--diagram-format` is `mermaid`, `dot`, `plantuml`, or `text`. `--direction` is `TB`, `LR`, `BT`, or `RL`. `--detail` is `low`, `medium`, or `high`. The nodes and edges come from the proposal.

```bash
over-engineer diagram "Count how many teas the office drinks" \
  --seed 9 \
  --diagram-format plantuml \
  --detail low
```

`--image svg` or `--image png` asks a local `dot` or `mmdc` program to render the picture. If that program is missing, the command fails.

## Optional AI

Procedural generation is the default. `--ai` sends the problem text to a local Ollama server. `--model`, `--endpoint`, and `--timeout` select that server. The same keys may sit in the configuration file.

Project notes are included only when you also pass `--allow-project-data`. The model text is accepted only when it is a complete proposal. Costs in that proposal are still marked fictional.

## Python API

```python
from lupaxa.over_engineer import Request, analyse_project, generate

proposal = generate(Request(problem="Show today's date", level="2", styles=("startup",), seed=1, currency="EUR"))
print(proposal.names.project)
print(proposal.estimates.total_cost_of_ownership)
print(proposal.disclaimer)

analysis = analyse_project(".", purpose="show the date", professional=True)
print(analysis.overall, analysis.findings)
```

`proposal.estimates.fictional` is true. `Request` accepts the same settings as the configuration file: `service_count`, `team_size`, `creep`, `buzzword_density`, `required_technologies`, `excluded_technologies`, `documents`, and `complete`.

## Exit Codes

| Code | Meaning                                                  |
| ---- | -------------------------------------------------------- |
| 0    | The command finished.                                    |
| 1    | The heuristic score is above `--fail-over`.              |
| 2    | The command, configuration, or input is wrong.           |
| 3    | Analysis could not read the path.                        |
| 4    | The AI provider failed or returned an unusable proposal. |

<a href="https://github.com/the-lupaxa-project">
  <img src="https://raw.githubusercontent.com/the-lupaxa-project/brand-assets/master/logos/components/footer-for-child-orgs.svg" alt="The Lupaxa Project Footer" width="100%" />
</a>
