# Releasing

1. Bump `VERSION` in `skills/unbot/scripts/unbot.py`, `version` in `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` and `skills/unbot/SKILL.md`, and add a CHANGELOG entry.
2. Run the tests: `python -m unittest discover -s tests -v`.
3. Build the claude.ai upload package from the repo root:
   - macOS/Linux: `cd skills && zip -r ../unbot.skill unbot -x "*/__pycache__/*" && cd ..`
   - Windows PowerShell: `Compress-Archive -Path skills\unbot -DestinationPath unbot.zip; Rename-Item unbot.zip unbot.skill`
4. Push `main` and wait for CI to pass.
5. Draft a GitHub release, create the `vX.Y.Z` tag on `main`, attach `unbot.skill`, and tick "Publish this Action to the GitHub Marketplace".
6. Move the `v1` tag to the new release so `aijacob/unbot@v1` users get it: `git tag -f v1 vX.Y.Z && git push -f origin v1`.
