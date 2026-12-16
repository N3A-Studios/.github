# Specs at N3A Studios

Every project says what it must do as numbered requirements, and its tests name the ones they check. A script
compares the two on every pull request, so we know what is promised and what is really tested.

## How we work

1. **Spec first.** A feature, a fix or a change starts as a line in `docs/specs/`: add a requirement, or change one.
2. **Then a test that names its ID**, and fails.
3. **Then the code**, until the test passes.
4. **Open a pull request.** The check builds the project, runs its tests and compares them with the specs.

A bug is either a requirement the code breaks (add the missing test) or one nobody wrote (write it, then fix it).
Typos, art swaps and refactoring that changes nothing for the player need no requirement.

## The format

Specs live in the project at `docs/specs/`:

- `README.md`: the index. It must name every area file.
- One file per area, e.g. `pandas.md`: a title `# Area name (PREFIX)`, a sentence or two, then one requirement per
  list item. Subfolders aren't read.

```markdown
# Bosses and dens (BOSS, DEN)
The big one at the end of each place, and knocking on its door.

- **BOSS-001** A boss loses at most a tenth of its health per second.
- **BOSS-002** The boss bar fits on a phone held sideways. [manual]
- **DEN-001** Nothing happens at the den until you press E. [todo]
- ~~**BOSS-003**~~ Retired, replaced by BOSS-001.
```

- **ID**: a prefix from the file's title, a dash, three digits. A prefix is 2 to 8 capitals or digits, or two of
  those joined by a dash (`ST-HUD`). The ID is bold, right after the list dash.
- **Tags** go at the end: `[manual]` only a person can judge it (looks, sound, feel); `[todo]` planned, not built.
- Longer requirements go on over indented lines.
- **Never reuse a number and never delete one.** A dropped requirement stays, struck through, saying what replaced it.
- A good requirement is one thing a player could notice, with its numbers: "a rock needs 12 hits", not "pandas are tough".
- American English: color, gray, canceled. Put a British word in backticks to quote it.

## Naming a requirement in a test

Any of these counts, in any kind of file:

```csharp
public void PANDA_017_Babies_take_thirty_rocks() { }   // a name can't have a dash, so _ is fine
// covers PANDA-017, PANDA-018
```

Only write the ID on a test that would fail if the requirement broke.

## The check

| Result | Meaning |
|---|---|
| Covered | a test that runs on every pull request names it |
| In game | only a check that needs the game running names it, so someone has to run that |
| Manual, todo | tagged so in the spec |
| Untested | nothing names it |

It also reports problems: an ID used twice, a test naming an ID that doesn't exist or is retired, a requirement
that doesn't parse, a file missing from the index, British spellings.

On your PC, from the project's folder (Python 3.8 or newer), with this repo next to it:

```
python ../.github/ci/spec_coverage.py --tests Tests --game-tests "scripts/*Smoke*.cs"
```

## Putting a project on specs

1. Copy [`spec-template/`](spec-template/) to `docs/specs/` and rename `area.md`.
2. Add `.github/workflows/check.yml`:

   ```yaml
   name: Check
   on:
     pull_request:
     push:
       branches: [main]
   permissions:
     contents: read
   jobs:
     check:
       uses: N3A-Studios/.github/.github/workflows/check.yml@main
       with:
         dotnet: 8.0.x                  # leave out when there's no C#
         test-command: dotnet test Tests
         tests: Tests
         game-tests: scripts/*Smoke*.cs  # leave out when there are none
         strict: false
   ```
3. Write down what the project does today, one area at a time, and put the IDs on the tests that already check it.
   Where the code and the tests disagree, ask; don't guess.
4. When nothing is untested and there are no problems, set `strict: true`. From then on a gap fails the check.

The checker comes from [DTM Mods](https://github.com/DTM-Mods/.github) and is under the MIT license ([LICENSE](LICENSE)).
