# bstack

**Use Product to decide what outcome is worth buying. Use Engineering to deliver the change. Bring the result back to Product to see whether it helped.**

| Work in front of you | Start here |
|---|---|
| A buyer, offer, price or acquisition question | [Product Launch](plugins/product-launch/skills/product-launch/SKILL.md) |
| An internal fix, implementation or code review | [Engineering Delivery](plugins/engineering/skills/engineering-delivery/SKILL.md) |
| A feature customers will use | Product writes the brief → Engineering checks the implementation → Product measures the outcome. |

Each plugin can be installed independently. The handoff is a short note you can paste into an existing issue or conversation. You can also read the Markdown and use it by hand.

## Try one feature brief

*Fictional example. These numbers illustrate a decision, not a measured result.*

1. **Buyer or user** — A shopkeeper placing a weekly supplier order.
2. **Problem and evidence** — Two of three pilot shops showed how they retype stock counts into a reorder sheet.
3. **Outcome and success measure** — In the next ordering cycle, at least two of those three shops place their order using an exported list.
4. **Acceptance checks** — An item with 3 on hand and a target of 10 exports a reorder quantity of 7. Another shop cannot read the list.
5. **Constraints and risks** — Use synthetic inventory for the engineering check. Outreach and access to real shop data need permission.

Engineering can demonstrate the correct export and access controls. Product then checks whether the participating shops actually placed orders with the list.

| Evidence after the cycle | Product decision |
|---|---|
| Two exports, no order records available | Unknown. Check orders linked to the list. |
| Two list-based orders from one shop, complete records | Missed. One of three shops qualified. |
| Two shops ordered from the list on time, third shop's records missing | Met. At least two of three qualified. The third remains unknown. |

Give each count its unit, who was eligible, the time window, the source and any gaps. Match them to the brief. This brief counts shops. One owner with two shops counts as two, and two orders from one shop count as one. Those orders count twice only when you measure order volume. Sending the same order again adds nothing.

## Local installation

Get the kit with `git clone https://github.com/pushpendrapratap/bstack.git`. Run the following from the folder containing this README when you choose to install. Each installation command selects one plugin. Keep hidden manifest directories when copying the kit. The marketplace identifier is independent of the enclosing folder name.

**Codex CLI** · Use a version that provides `codex plugin marketplace add --help`. Register the local catalog and install the plugin or plugins you want. Confirm discovery with the final list command. [Codex plugin packaging](https://developers.openai.com/plugins/build/plugins)

```sh
codex plugin marketplace add .
codex plugin add product-launch@bstack
codex plugin add engineering@bstack
codex plugin list --marketplace bstack
```

**Claude Code CLI** · With its plugin commands available, validate and register this local catalog. Install either plugin, then inspect the installed list. [Claude Code marketplace setup](https://code.claude.com/docs/en/plugins/create-marketplace) · [Manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference)

```sh
claude plugin validate .
claude plugin marketplace add ./
claude plugin install product-launch@bstack
claude plugin install engineering@bstack
claude plugin list
```

Host version and administrative settings can affect local plugin availability.

## Automatic skill selection

[The BStack rule](ROUTING.md) tells the assistant which installed skills to open before it starts work. This matters when the client shows only skill names. Ask in ordinary language. A dependency review uses Engineering, a buyer decision uses Product, and a buyer decision with an implementation plan uses both. A simple rewrite skips both.

Installing a plugin does not add this rule. Without it, ask for the skill by name. A small local test gave both clients the same 16 made-up requests in plain wording.

| With the rule | Codex CLI | Claude Code |
|---|---|---|
| Opened exactly the right skills | 16 of 16, up from 8 | 16 of 16, up from 7 |
| Median extra wait | 0.9 seconds | 2.2 seconds |
| Extra tokens, including cached ones | 39% | 71% |

**One-time setup.** Copy the text of `ROUTING.md` into a place the client loads by itself when it starts. These steps worked from a blank setup with Claude Code 2.1.358 and Codex CLI 0.180.0.

**Claude Code** · Save the text as `~/.claude/bstack.md`. Then add this line to `~/.claude/CLAUDE.md`. [Import syntax](https://code.claude.com/docs/en/memory)

```text
@~/.claude/bstack.md
```

**Codex CLI** · Put the text in the `developer_instructions` setting of `~/.codex/config.toml`, above the first `[section]`. If the setting is already there, put its text and the rule together inside one pair of `'''`. [Settings reference](https://learn.chatgpt.com/docs/config-file/config-reference)

```toml
developer_instructions = '''
(the text of ROUTING.md)
'''
```

Below a `[section]`, Codex ignores the setting without a warning. A note that only asks the assistant to read another file is not enough either. Codex skipped one in our test. Preserve existing instructions and permissions. Replace only the BStack section when updating, or remove it to undo the change. Start a fresh session after changing instructions.

**Check the result.** In a new Claude Code session, run `/context all`. `bstack.md` should be listed under Memory Files. For Codex, run this command. It should print `1` or more, and `0` means the rule did not load.

```sh
codex debug prompt-input hello | grep -c 'Choose once from the requested work'
```

Then ask for a code review in one fresh session and a plain rewrite in another. The first should open `engineering-delivery` and the second neither skill. The rule guides selection and adds checks for reusable corrections, review coverage, interactive behavior and product handoffs. It grants no authority to edit, publish, spend or contact anyone.

### Check an interactive result

Use the same state for the graphic, visible readout and accessible description. For a 60-second dial, derive these expectations without the app's formatter.

| Step | Hand | Visible and accessible time |
|---|---|---|
| 59 seconds | One tick before the top | 0 minutes, 59 seconds |
| Advance once | At the top | 1 minute, 0 seconds |
| Step back | One tick before the top | 0 minutes, 59 seconds |

Check the rendered hand and both readouts. A shared calculation can make all three agree on the wrong answer.

## Maintain the kit

Keep personal preferences, private examples and one-time permissions local. For a transferable correction, refine the existing instruction with a sanitized failure and the expected result. Update only the authorized maintained source. Leave installed copies alone. For a recurring error, prefer an enforceable check. Run the [routine comparison](ci/quality/ROUTINE.md) for skill edits and add a matched case for the behavior being changed. Installation and publication remain separate decisions.

<details>
<summary>Where these checks came from</summary>

- [Harness²](https://github.com/google-research/harness2) inspired the comparison of narrow and reusable corrections. BStack also keeps the unchanged version in contention.
- [Pretraining Handbook](https://github.com/hmason/pretraining-handbook) informed the check for interacting changes.
- [Cloudflare](https://github.com/cloudflare/security-audit-skill) inspired explicit review coverage. A file that a skill links to can change who may publish while the skill itself stays the same, so review linked files too.
- [OSV-Scanner](https://github.com/google/osv-scanner) illustrates offline inventory checks. For a pip freeze file named `requirements.lock`, select the pip requirements parser. Use `--offline` with a dated, preloaded database.
- [Claude Code Best Practice](https://github.com/shanraisshan/claude-code-best-practice) inspired checking the unit at the receiving end of the handoff.
- [Anatomy](https://github.com/wheresryan22/anatomy) connects a diagram to its readout. The dial above adds an independent check in both directions.

Other influences include [gstack](https://github.com/garrytan/gstack) and [pstack](https://github.com/cursor/plugins/tree/main/pstack). The plugins use original instructions and require no upstream packages.

</details>

## Share the kit

Each folder under `plugins/` contains its own host manifests, skill and any required references. To distribute a single folder through another marketplace, retain its contents and register it in that catalog. The included two catalogs expect both folders beside this README.

Keep real feature briefs, buyer details, credentials, payment records and private launch cards outside the shareable tree. Inspect hidden files and examples before sharing. See the [MIT license](LICENSE) for reuse terms.

## Release qualification

Every skill release requires comparative evidence on Codex and Claude Code. The [quality gate](ci/quality/README.md) describes the evaluation, review and publication steps.
