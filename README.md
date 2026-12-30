# ai-skills

A public collection of 54 Codex skills and two design references. Each [upstream revision](sources.json) is pinned. The repository includes the skill files and supporting assets so a restore does not depend on upstream branches.

## Restore a cloud computer

1. Add this repository to the Codex Cloud environment and open its setup editor.
2. Under **Scripts → Install script**, enter the command below. Adjust the checkout path if the environment uses a different folder.
3. Choose **Apply to this chat**. After the installer reports 54 verified skills, choose **Save for future chats** in the setup editor.
4. Start a new chat in the published environment. Run the verification command below and check the skill picker for `$quality-expert`.

```sh
python3 /workspace/ai-skills/install.py
```

For a local Linux checkout, run these commands from the repository root.

```sh
python3 install.py
python3 install.py --verify
```

Use Python 3.10+, Node.js 24 and npm. Allow access to registry.npmjs.org during initial installation. The installer uses pnpm 10.6.2 with the bundled lockfile, disables dependency installation hooks and builds Understand Anything locally. Allow about 2 GB of free space for the checkout, build and package cache.

## What's inside

| Library | Entries | Installed location |
|---|---:|---|
| [Writing, design and visualization](skills/) | 12 | `~/.agents/skills` |
| [Felix Geelhaar's expert skills](https://github.com/felixgeelhaar/skills) | 32 | `~/.agents/skills` |
| [Understand Anything](understand-anything/) | 10 | `~/.codex/understand-anything` with links in `~/.agents/skills` |
| [Design references](references/) | 2 | `~/.agents/references` |

The [catalog](CATALOG.md) links to each definition and its source. References include Google's [specification](references/design.md/docs/spec.md) and the [design examples](references/awesome-design-md/design-md/).

## Restore behavior

The installer keeps matching packages, restores missing ones and stops on a conflicting file or link. It does not replace local customizations. Back up and move the conflicting package out of the destination before retrying. A second run checks the same installation without fetching dependencies. Optional tools and provider permissions mentioned by individual skills depend on the host.

To test independently, run `bash test.sh`. It uses a temporary installation, verifies all definitions and links, checks a repeat install, and simulates a local edit. No cloud settings are changed by this test.

## Maintenance

Review changes to upstream code and instructions before updating the snapshot. Replace the relevant files together with their licenses, update the corresponding source revision in `sources.json`, and rerun the restore test. Publish a new setup snapshot when you want new chats to receive an update. Keep credentials and personal data out of this public repository. Third-party materials retain their own license terms.
