# Fab Inspector Rules Library

Browse the library at <https://natvang.github.io/fab-inspector-rules-library/>.

A searchable, static web client for browsing and downloading reusable
[Fab Inspector](https://github.com/NatVanG/fab-inspector) rules for Microsoft Fabric.

Browse individual rules or whole rulesets, search names, IDs, descriptions and
JSON, and filter by item type, ruleset and tags. Tag search matches partial text
in a rule's optional `tags` string array, ignoring case and surrounding search
whitespace. Rules without tags match only when tag search is empty. In Rulesets
view, a ruleset matches when a rule satisfies both the item-type and tag filters.
JSON previews
include a copy action. Individual rules download as valid `{"rules": [...]}`
rulesets; whole-ruleset downloads preserve the original file, including metadata.
Filters affect browsing only, never the contents of a whole-ruleset download.
The Rulesets view is selected by default. Both view buttons show the number of
matches for the current search and filters. Results are paged in groups of 12;
use Previous and Next to browse them. Switch between Cards and List layouts
without changing the current page or selections. Changing a filter or sort order
returns both views to their first page.
In the **Rulesets** view, **Copy URL** copies a raw GitHub URL for the whole
ruleset. Choose **Branch head (main)** for a URL that follows future commits,
or **Current commit SHA** for a URL pinned to the commit used to build the site.
The SHA is embedded at build time, not fetched from GitHub while browsing.

Select **Include in catalog** on multiple rulesets, optionally edit the catalog
name, and use **Download catalog JSON**. Selections survive search, filters and
view changes; **Clear selection** removes them. The downloaded file follows
[Fab Inspector's catalog format](https://github.com/NatVanG/fab-inspector/blob/main/ExampleRules/23-RulesCatalog.json):
`{"name": "...", "ruleSets": [{"name": "...", "type": "url", "path": "https://..."}]}`.
It references complete source files, including disabled rules, using the chosen
URL mode. Commit-pinned links require those files to exist in the published
commit; uncommitted local edits are not available through GitHub URLs.

In the **Rules** view, select **Include in ruleset** on one or more rules,
optionally edit the ruleset name, and use **Download ruleset JSON** to combine
them into a `{"name": "...", "rules": [...]}` file.
Rules retain all their original properties, including disabled status. Rule
selections are independent of catalog selections and survive searches, filters
and view changes; **Clear selection** clears the current builder's selections.

The client displays rules; it does not execute them or connect to Fabric.

For embedding, add `?embed=true` to the page URL to hide the navigation header,
introductory section, and library headings. The library and footer remain available. Without
`embed=true`, the full page is shown. In embed mode, HTTP and HTTPS links open in
a new browser window or tab instead of navigating the embedded page; downloads
are unaffected.

Use the moon/sun button in the header to switch themes, or add
`?theme=dark` to start in dark mode. Combine the parameters as
`?embed=true&theme=dark` for a dark embedded library. Light mode is the default;
the button changes the current page only and does not change the URL.

## Contributing new ruleset

Place valid JSON files in the root `rulesets/` directory. Nested folders and
`.json` extensions of any case are supported. Each file must contain an object
with a `rules` array of JSON objects, following Fab Inspector's format:

```json
{
  "name": "Copy job checks",
  "description": "Check copy job configuration.",
  "rules": [
    {
      "id": "CHECK_COPYJOB_JOBMODE",
      "name": "Copy jobs use Batch mode",
      "itemType": "CopyJob",
      "tags": ["configuration", "batch"],
      "part": "copyjob-content.json",
      "test": [{ "var": "properties.jobMode" }, "Batch"]
    }
  ]
}
```

Ruleset-level `name` and `description` are optional display metadata. Without a
name, the filename becomes the display name. Rules are displayed using their
`name`, then `id`, then their position in the file. All rule properties are
preserved. Missing `disabled` is treated as enabled, as in Fab Inspector.

Commit the file and open a pull request so the contribution can be reviewed and
merged. After it is merged, the next Pages deployment includes it automatically.
No hand-maintained manifest is needed. Invalid JSON or an invalid ruleset shape
fails the build with the source filename; validation does not replace Fab
Inspector's own rule validation.

## Sample collection

`rulesets/samples/` contains seven rules across three sample rulesets: copy job
configuration, Lakehouse shortcuts and report usability. They include enabled
and disabled rules, with and without tags, for trying search, item-type and tag
filters, previews and downloads.

The rule expressions are adapted from Fab Inspector's
[CopyJob](https://github.com/NatVanG/fab-inspector/blob/main/ExampleRules/00-CopyJob-Rules.json),
[Lakehouse](https://github.com/NatVanG/fab-inspector/blob/main/ExampleRules/13-Lakehouse-Rules.json)
and [Report](https://github.com/NatVanG/fab-inspector/blob/main/ExampleRules/37-Report-base-rules.json)
examples, with descriptive display metadata added. They inspect definitions
without calling external APIs. These are illustrative checks, not a recommended
production policy; review their expressions, limits and required definition
parts before executing them with Fab Inspector. You can remove or replace the
sample files independently of the best-practice collection.

## Fabric best-practice rules

`rulesets/fabric-best-practice/` contains 57 individually downloadable rules
imported from the [Fab Inspector test harness](https://github.com/NatVanG/fab-inspector-test-harness/tree/f651610a319d09d8710ef0549ab52bb1b32a7dc8/fabric-best-practice-rules),
at revision `f651610a319d09d8710ef0549ab52bb1b32a7dc8`. It also includes the
multi-rule `PBI-report-base-rules.json`, adapted from Fab Inspector's
[`Rules/Base-rules.json`](https://github.com/NatVanG/fab-inspector/blob/main/Rules/Base-rules.json).
The corresponding fixtures and expected rule IDs for the 57 individual rules
are in `test/rule-fixtures/fabric-best-practice/`; the upstream MIT license is
in `test/UPSTREAM-LICENSE`. Schema links point to the recorded revision, and
outdated "untested" warnings have been clarified. The multi-rule base rules
file has no matching pass/fail fixture suite and is explicitly skipped by the
fixture runner. Existing sample rulesets remain separate.

Each imported rule passed its upstream pass and fail fixture with the
published Fab Inspector container image. For API rules, the tests replace
`apiget` calls with fixture responses and run a temporary rule as a Notebook;
they also enable the temporary copy if it is disabled. They do not test live
Fabric APIs, authentication, permissions, or tenant configuration. The
fixtures assert pass/fail behavior for the expected rule ID, not every value in
`expected.json`. These examples do not establish production or compliance
suitability. Review and adapt each rule's thresholds, naming patterns,
allowlists, scope, required API permissions, and other assumptions before use.

Upstream rules 37–39, 43–50, and 53–55 are not included because they had no
complete pass/fail fixture sets at the recorded revision.

### Additional report rules

Eight more single-rule `Report` files, named `report-*.json`, are adapted from
the [fab-test PBIR custom rules](https://github.com/clientfirsttech/fab-test/blob/f3733cc2ad5a1a0486d9c8554e9d600c7eef90b9/src/fab_test/metadata/rules/pbi-inspector-custom-rules.json).
Their IDs are renamed in this library's `REPORT_` style:

| Rule ID | Source ID | Log type |
|---|---|---|
| `REPORT_NO_PYTHON_VISUALS` | `NO_PYTHON_VISUALS` | error |
| `REPORT_NO_R_VISUALS` | `NO_R_VISUALS` | error |
| `REPORT_VISUALS_MISSING_CUSTOM_TITLE` | `ENSURE_NON_DEFAULT_TITLES` | warning |
| `REPORT_VISUAL_HEADERS_ON_SLICERS_AND_NAVIGATORS` | `NO_VISUAL_HEADERS_FOR_CERTAIN_VISUALS_1` | warning |
| `REPORT_VISUAL_HEADERS_ON_TEXT_SHAPES_AND_BUTTONS` | `NO_VISUAL_HEADERS_FOR_CERTAIN_VISUALS_2` | warning |
| `REPORT_SLICER_SEARCH_TEXT_SAVED` | `SLICER_SEARCH_INPUT_SHOULD_BE_EMPTY` | warning |
| `REPORT_VISUAL_FILTERS_VISIBLE_IN_FILTER_PANE` | `NO_VISUAL_LEVEL_FILTERS_VISIBLE_IN_FILTER_PANEL` | warning |
| `REPORT_VISUAL_FILTERS_UNLOCKED_IN_FILTER_PANE` | `NO_VISUAL_LEVEL_FILTERS_UNLOCKED_IN_FILTER_PANEL` | warning |

The rule logic is unchanged from the source. The Python and R rules stay errors
because Microsoft retires those visuals in May 2027. The others are style and
usability conventions, so they are warnings here, where the source uses errors.
`REPORT_NO_R_VISUALS` does not detect R-powered custom visuals, which also retire.

Their fixtures are in `test/rule-fixtures/fabric-best-practice/report-*/`.
The Python, R and filter-pane fixtures are copies of two fab-test reports at the
linked commit, without their `StaticResources/` base themes:

- **Python and R rules:** the fail case is `R and Python Visuals.Report`,
  saved by Power BI Desktop with one visual of each kind. The pass case is
  `ThinReport.Report`, which has none.
- **Filter-pane rules:** the fail case is `ThinReport.Report`, whose visual
  filters cover the hidden and locked combinations. The pass case is the same
  report with the filter pane turned off in `report.json`, the edit that
  fab-test's own pane-off test makes.

fab-test's MIT license is in `test/FAB-TEST-LICENSE`. The fixtures for the
title, header and slicer-search rules are small synthetic reports written for
this library, because fab-test has no fixtures for those rules.

## WAF security profiles

`rulesets/WAF-security/` contains three profiles with 11 workspace-level API
checks (`itemType: "none"`):

- [Foundational Workspace Checks](rulesets/WAF-security/foundational.json):
  workspace identity, role-assignment evidence, no entire-tenant write roles,
  and an explicit administrator.
- [Customer-Managed Key Requirements](rulesets/WAF-security/cmk-required.json):
  encryption evidence, active CMK status, a versionless key identifier, and
  active reported item groups. Select only where CMK is required and supported.
- [Restricted Workspace Networking](rulesets/WAF-security/restricted-network.json):
  explicit inbound and outbound public-access actions and default-deny in both
  directions. Select only where network isolation is required and supported.

All rules retain the `security` and `waf` tags. Additional searchable tags include
`workspace`, `identity`, `access-control`, `encryption`, `customer-managed-keys`,
`key-vault`, `networking`, and `network-isolation`; evidence checks also use
`evidence`. Names and descriptions identify each profile's scope and limits.
These are policy candidates, not proof of WAF compliance or organizational approval.
They query the workspace selected by `context-fabricworkspace` and require
authorized Fabric API access; they do not remediate settings.

The profiles do not assess effective group membership, item-level sharing,
key lifecycle, or connectivity-exception effectiveness. Separate best-practice
rules cover group-based privileged roles, administrator counts, approved service
principals, and some firewall/resource-instance restrictions. Review those rules'
assumptions and obtain policy approval rather than treating every omitted check
as a new requirement.

The matching suites in `test/rule-fixtures/WAF-security/` contain 27 synthetic
API-response cases covering all 11 rules. Each case executes the complete
profile and asserts a boolean result for every rule ID; every rule must have
both passing and failing cases. Cases distinguish usable evidence from policy
compliance and cover missing/error responses, incomplete role pagination,
tenant write access, absent admins, CMK transitions and versioned keys,
omitted/empty/malformed item groups, and missing network directions.
Microsoft Learn Core API v1 and CMK documentation sources are recorded in each
suite's `expected.json`. Deliberately invalid responses test evidence rejection;
these fixtures are not deployable Fabric items.

The runner mocks API responses using the same offline Notebook approach as the
best-practice collection, accepting both scalar and array-form `apiget` calls.
It does not contact Fabric or Key Vault. Fixture validation does not establish
API permissions, platform support, effective security, or WAF compliance.

## Local development

Requires Node.js 22+; no npm dependencies or installation step.

```sh
npm test
npm run build
npm run preview
```

Open <http://localhost:4173>. The preview command requires Python 3. Rebuild
after changing rulesets or files under `web/`; the preview serves `dist/`.
Serve over HTTP rather than opening `index.html` directly so the browser can
fetch the generated catalog and JSON files.

Rule fixture tests run through GitHub Actions using the published Fab Inspector
Docker image. Set the repository Actions variable `FAB_INSPECTOR_VERSION` to
an image tag such as `v4.2.0` for pull requests and pushes. A manual workflow
run can override it with the `fab_inspector_version` input; if neither is set,
the tag defaults to `latest`. The workflow pulls, inspects, and tests the same
image. It invokes `scripts/run-rule-fixtures.py`; no PowerShell dependencies
are needed.
Each ruleset matches a fixture folder
by its relative path and filename without `.json`: for example,
`rulesets/fabric-best-practice/approved-custom-theme-enforcement.json` uses
`test/rule-fixtures/fabric-best-practice/approved-custom-theme-enforcement/`.
Single-rule folders contain `pass/`, `fail/`, and `expected.json` with a
`ruleId`. Multi-rule suites use a `cases` object in `expected.json`, mapping
each case folder name to an explicit boolean outcome for every source rule ID.
Each case folder contains its fixture files (`api-responses.json` for API
profiles). Missing/extra rule IDs, non-boolean expectations or results, missing
results, and rules without both passing and failing cases fail the workflow.
Missing fixtures also fail; illustrative rulesets under `rulesets/samples/`
are skipped when they have no fixtures.

The fixture runner's regression tests use the Python standard library and run
in CI before container execution. Run them locally with:

```sh
python -m unittest discover -s test -p 'test_*.py'
```

The workflow invokes the container without networking and mounts the rules,
fixtures, and temporary output. The mutable `latest` tag follows new Fab
Inspector releases, so test results can change without repository changes.
GitHub Actions logs the pulled image digest for traceability; pin a version tag
to select a specific release.

## Discovery index for agents

The Pages build publishes a compact, versioned JSON index at
<https://natvang.github.io/fab-inspector-rules-library/api/v1/index.json>.
It is a static file, not a server-side search endpoint: download it and filter
locally. It excludes rule expressions and does not change the existing website
or its full `catalog.json`. The index is regenerated from all rulesets by the
Pages workflow; it becomes public after a successful deployment from `main`.

The index has this shape (the SHA is supplied by the build):

```json
{
  "schemaVersion": 1,
  "source": {
    "repository": "NatVanG/fab-inspector-rules-library",
    "commitSha": "<40-character commit SHA>"
  },
  "rules": [{
    "id": "SEMANTICMODEL_DIRECTLAKE_DIRECTQUERY_FALLBACK_DISABLED",
    "name": "Direct Lake Semantic Model Must Disable DirectQuery Fallback",
    "description": "For models containing directLake mode tables, returns a marker if directLakeBehavior is not DirectLakeOnly. WARNING: This rule was AI-generated and tested only against sample fixtures. Review before production use.",
    "itemTypes": ["SemanticModel"],
    "tags": ["semantic-model", "direct-lake", "performance"],
    "disabled": false,
    "rulesetPath": "fabric-best-practice/direct-lake-disable-directquery-fallback.json",
    "ruleIndex": 0
  }]
}
```

`rulesetPath` is relative to `rulesets/`, and `ruleIndex` is the zero-based
position within that source file. Together they identify a rule even when IDs
are absent or duplicated. `itemTypes` is always an array; missing or invalid
values result in an empty array, not a wildcard. Non-string array entries are
omitted. `tags` is an array of the source's string tags, or an empty array.
`disabled` is true only when the source explicitly sets it to `true`. A missing
or non-string ID is `null`; a missing name falls back to the ID or rule position,
and a missing or non-string description becomes an empty string. Full source
properties remain available in the original rulesets.

To resolve a matching entry at the indexed revision, construct
`https://raw.githubusercontent.com/{repository}/{commitSha}/rulesets/{rulesetPath}`,
percent-encoding each path segment of `rulesetPath`. Use the index's SHA, not
`main`, so `ruleIndex` and the downloaded source refer to the same revision.
Local builds can include uncommitted rules that do not exist at their recorded
commit; use a deployed index for remotely retrievable sources. A Pages
deployment can lag behind repository changes.

### Suggested skill instructions

Add the following to the rule-discovery skill as a **source-selection step
before** its existing Fab Inspector MCP workflow:

1. If an approved rules file or catalog is already specified, use it; do not
   substitute library results. Otherwise, fetch the discovery index URL above,
   check `schemaVersion` is `1`, and record its repository and commit SHA.
   Treat fetch, parse, or unsupported-version errors as discovery failures.
2. Filter locally for the intended item types and, if requested, tags, rule
   names, descriptions or IDs. Match tags by exact value, case-insensitively,
   using any-match semantics when mirroring MCP's comma-separated tag filter. Do not treat
   missing item types as universal matches. Rules tagged with item type `none`
   include API or workspace-level checks and require separate scope review;
   they are not automatically discovered by an item-type match.
3. Treat results as candidates, not approved policy. Report disabled rules and
   possible gaps, including rules with missing item types. An empty result does
   not establish that no applicable rule exists or that an item is compliant.
4. Fetch candidate rulesets using the indexed commit and path. Locate each
   candidate by `ruleIndex`, verify its ID when present, and review the complete
   rule, warnings, required parts, permissions and assumptions. A ruleset can
   contain other rules, including disabled ones; filtering the index does not
   change its contents. Do not silently include or exclude rules or change tags.
5. Obtain approval for the intended source and scope. Provide the approved
   rules file or catalog to Fab Inspector MCP `discover_rules`, using the same
   selected tags as the subsequent inspection. Inspect actual artifacts and
   report the source, revision, scope, tags, failures and untested checks.

## GitHub Pages

In the repository's **Settings > Pages**, set **Source** to **GitHub Actions**.
The `Deploy rules library to GitHub Pages` workflow runs Node tests,
container-backed rule fixture tests, and the build on pull requests, pushes to
`main`, and manual runs. Deployment follows successful checks on `main` only.
After deployment the site is available at
<https://natvang.github.io/fab-inspector-rules-library/>.

All application and download paths are relative, supporting both project Pages
URLs and custom domains. The build copies the web client, generated catalog and
discovery index, and ruleset JSON into `dist/`. No server, API key or runtime
GitHub API calls are needed. Fonts and styling have no third-party runtime dependencies.
The build adds content-based version URLs to scripts and styles so deployments
do not pair new filter markup with stale cached JavaScript.

## Branding

The client reuses the [Fab Inspector logo](https://github.com/NatVanG/fab-inspector/blob/main/docs/Images/FabInsp_500x500.png)
and its pink accent in light mode. Dark mode uses the navy, blue and pale text
palette of the Fab Inspector Avalonia UI. The
unmodified [official Microsoft Fabric icon](https://learn.microsoft.com/en-us/fabric/fundamentals/icons)
illustrates Fab Inspector applying JSON rules to Fabric items and settings; it
does not imply Microsoft affiliation or that this library executes inspections.
Both logos are served locally from `web/assets/`, alongside their source and
license notices in `NOTICE.txt`, and copied into the Pages build.
