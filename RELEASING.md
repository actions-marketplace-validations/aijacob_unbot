# Releasing

1. Bump `VERSION` in `skills/unbot/scripts/unbot.py`, `version` in `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `.cursor-plugin/plugin.json` and `skills/unbot/SKILL.md`, update the `uses: aijacob/unbot@vX.Y.Z` examples in the README and SKILL.md, and add a CHANGELOG entry. `TestPackage` fails until every one agrees.
2. Run the tests: `python -m unittest discover -s tests -v`.
3. Build the claude.ai upload package from the repo root:
   - macOS/Linux: `cd skills && zip -r ../unbot.skill unbot -x "*/__pycache__/*" && cd ..`
   - Windows PowerShell: `Compress-Archive -Path skills\unbot -DestinationPath unbot.zip; Rename-Item unbot.zip unbot.skill`
4. Push `main` and wait for CI to pass.
5. Draft a GitHub release, create the new `vX.Y.Z` tag on `main` from the release form, attach `unbot.skill`, and tick "Publish this Action to the GitHub Marketplace".
6. Re-run the false-positive benchmark on the human READMEs listed in the README and update the score table.
