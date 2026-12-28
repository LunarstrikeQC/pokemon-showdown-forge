# Forge Team File (.fgtm) — Specification 1.0

Author / change controller: Eric-Carl Derome
Date: 2026-12-28
Status: published 2026-12-28 in the Pokemon Showdown Forge repository
(docs/FGTM-SPEC-1.0.md) for IANA media type registration.
Reference implementation: docs/fgtm.js in the same repository
(import/export .fgtm alongside raw text, .txt and URL import).
Proposed media type: `application/vnd.pokemon-showdown-forge.fgtm+json`
File extension: `.fgtm`

## 1. Purpose

A `.fgtm` file is an enriched Pokémon Showdown team file produced and read by
Pokémon Showdown Forge. Unlike a plain Showdown export (raw text, `.txt`, or a
paste URL), it carries the team together with the context needed to reproduce,
validate, and understand it: battle format, generation constraints, tier/banlist
snapshot, author notes, and provenance. Forge must continue to accept raw text,
`.txt`, and URL imports, and must always be able to export the plain Showdown
text form, so `.fgtm` never locks a team away from Showdown itself.

## 2. Container and encoding

- The file is a single JSON object, UTF-8 encoded, no BOM.
- Encoding consideration for transport: `binary` (JSON lines may exceed 998
  octets), per RFC 6838 section 4.8.
- Maximum recommended size: 1 MiB. Readers MUST reject files over 16 MiB.
- No compression, no embedded binaries, no executable content.

## 3. Signature and version

The first key of the object is the signature:

```json
{"fgtm": "1.0", ...}
```

- Key `fgtm` is REQUIRED and MUST be the first key written by producers.
- Its value is the specification version string, `MAJOR.MINOR`.
- Readers MUST reject a file whose `fgtm` key is absent, and MUST refuse a
  major version they do not support rather than guessing.
- Magic bytes for file-type detection: the file begins with `{"fgtm":`
  (optionally after insignificant JSON whitespace).

## 4. Fields

| Field | Type | Required | Meaning |
|---|---|---|---|
| `fgtm` | string | yes | Signature + spec version, e.g. `"1.0"` |
| `name` | string | no | Team name, max 200 chars |
| `format` | object | yes | `{ "id": "gen9ou", "generation": 9, "ruleset": ["..."] }` — Showdown format id the team was built for |
| `constraints` | object | no | Generation constraints used (species clause, item clause, required/banned Pokémon, moves, items, abilities, Tera types, etc.), free-form keys documented by the producing tool |
| `tiers` | object | no | `{ "snapshotDate": "2026-12-28", "source": "...", "bans": ["..."] }` — tier/banlist state the team was validated against |
| `team` | object | yes | `{ "export": "<Showdown export text>", "sets": [ ... ] }` — `export` is the canonical plain-text team; `sets` is an optional structured mirror (species, item, ability, level, shiny, happiness, EVs, IVs, nature, moves, Tera type) |
| `notes` | string | no | Author notes, plain text, max 10000 chars. Untrusted text: render escaped, never as HTML |
| `provenance` | object | yes | `{ "created": "2026-12-28T12:09:00-05:00", "tool": "Pokemon Showdown Forge", "toolVersion": "...", "source": "generated\|imported\|edited" }` |
| `checksum` | object | yes | `{ "algorithm": "sha-256", "value": "<hex>" }` |

Unknown fields MUST be ignored by readers (forward compatibility within a
major version) and SHOULD be preserved on re-export when practical.

## 5. Checksum

`checksum.value` is the lowercase hex SHA-256 of the canonical JSON encoding of
the whole object with the `checksum` field removed. Canonical encoding: UTF-8,
keys sorted lexicographically at every level, no insignificant whitespace,
numbers in shortest round-trip form. A reader that finds a checksum mismatch
MUST warn and MUST NOT silently treat the file as validated; it MAY still show
the team as untrusted content.

## 6. Security considerations

- No active or executable content. The format is declarative JSON data only.
- `notes`, `name`, and any string field are untrusted input: escape on display,
  never interpret as HTML, script, or shell.
- URLs appearing in fields MUST NOT be fetched automatically.
- Size limits (section 2) guard against decompression/parser exhaustion; JSON
  parsers should enforce nesting depth limits.
- The checksum provides integrity against accidental corruption and casual
  tampering; it is not a signature and provides no authenticity or privacy.
  Confidentiality/integrity in transit are external (e.g. TLS).
- Team data itself is not sensitive by design; authors should not put personal
  data in `notes`.

## 7. Interoperability

- Any JSON parser can read the file; the `+json` suffix signals this.
- The embedded `team.export` text is byte-compatible with the Pokémon Showdown
  teambuilder import, so a `.fgtm` team can always be reduced to the plain
  format Showdown already accepts.
- Forge is the reference producer/consumer. Other tools may implement this
  specification freely.

## 8. Example (abbreviated)

```json
{"fgtm":"1.0","name":"Exemple","format":{"id":"gen9ou","generation":9},
"constraints":{"itemClause":true},
"tiers":{"snapshotDate":"2026-12-28","source":"Forge upstream data","bans":[]},
"team":{"export":"Pikachu @ Light Ball\nAbility: Static\n...","sets":[]},
"notes":"","provenance":{"created":"2026-12-28T12:09:00-05:00",
"tool":"Pokemon Showdown Forge","toolVersion":"1.3.0","source":"generated"},
"checksum":{"algorithm":"sha-256","value":"<64 hex chars>"}}
```
