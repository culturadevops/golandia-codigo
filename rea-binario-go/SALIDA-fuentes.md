# Fuentes (consultadas 2026-12-09T02:14Z)

```
$ gh api repos/morluto/rea --jq "{full_name, license: .license.spdx_id, created_at, stargazers_count, forks_count, language}"
{"created_at":"2026-04-14T00:51:32Z","forks_count":118975,"full_name":"morluto/rea","language":"TypeScript","license":"MIT","stargazers_count":493757}
$ gh api repos/morluto/rea/releases/latest --jq "{tag_name, published_at}"
{"published_at":"2026-11-30T04:45:17Z","tag_name":"rea-agents-7.0.0"}
$ npm view rea-agents version
7.0.0
$ gh api repos/burrowers/garble/releases/latest --jq "{tag_name, published_at}"
{"published_at":"2026-09-19T15:01:13Z","tag_name":"v0.18.0"}
$ gh api repos/NationalSecurityAgency/ghidra/releases/latest --jq "{tag_name, published_at}"
{"published_at":"2026-10-22T08:31:12Z","tag_name":"Ghidra_12.2_build"}
```
