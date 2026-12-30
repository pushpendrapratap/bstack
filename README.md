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

Engineering can demonstrate the correct export and access controls. Product then checks whether the participating shops actually placed orders with the list. A passed export test leaves that question open.

## Local installation

Run the following from the folder containing this README when you choose to install. Each installation command selects one plugin. Keep hidden manifest directories when copying the kit. The marketplace identifier is independent of the enclosing folder name.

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
claude plugin marketplace add .
claude plugin install product-launch@bstack
claude plugin install engineering@bstack
claude plugin list
```

Ask for the installed skill by name. For the combined workflow, request both stages explicitly and pass the brief back for outcome review. Host version and administrative settings can affect local plugin availability.

## Keep a practice only if it earns its place

Apply feedback to the current task first. Would the same change help a different team with the same problem? If so, the first report can justify a small edit to the maintained source when authorized. Find the existing instruction and refine it with a sanitized failure and the expected behavior. Keep individual preferences, private examples and one-time permissions local to their context.

Try the change on a representative case and a counterexample. A receipt for a sandbox payment should fail a revenue check while a confirmed customer payment should pass. Compare errors caught, user outcome and extra effort before claiming a benefit. If an error recurs, prefer a check that catches it automatically. Treat installation and publication as separate decisions.

Method inspiration includes [gstack](https://github.com/garrytan/gstack) and [pstack](https://github.com/cursor/plugins/tree/main/pstack). These plugins use original instructions and require neither upstream package.

## Share the kit

Each folder under `plugins/` contains its own host manifests, skill and any required references. To distribute a single folder through another marketplace, retain its contents and register it in that catalog. The included two catalogs expect both folders beside this README.

Keep real feature briefs, buyer details, credentials, payment records and private launch cards outside the shareable tree. Inspect hidden files and examples before sharing. See the [MIT license](LICENSE) for reuse terms.

## Release qualification

Every skill release requires comparative evidence on Codex and Claude Code. The [quality gate](ci/quality/README.md) describes the evaluation, review and publication steps.
