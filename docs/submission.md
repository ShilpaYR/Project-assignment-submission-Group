# CMPE 297 handoff

## Before submitting

1. Check the topic and promised deliverables against the submitted proposal. No confirmed proposal was available for this build.
2. Review the proposed assignments in the report. Replace synthetic speech with the three real presenters using the [recording guide](../video/README.md). Verify the course policy on AI assistance. Record a live walkthrough if required.
3. Upload the approved 1080p video to YouTube as Unlisted or Public. Add its URL to the README, supplementary material and closing slide. See video/README.md for the chapter list.
4. Publish the project from a clean, extracted directory. The command below clones the specified repository, checks that no tracked files exist, commits the submission and pushes to main. It never force pushes.

```bash
bash publish.sh
```

If GitHub CLI is installed but not authenticated, use gh auth login followed by gh auth setup-git in your own terminal. Never put an access token in a file.

## Manual alternative

Run from the extracted project root. Only proceed with the copy if git ls-files returns nothing in the new clone.

```bash
git clone https://github.com/ShilpaYR/Project-assignment-submission-Group.git ../InkCheck-submit
git -C ../InkCheck-submit ls-files
rsync -a --exclude='.git' --exclude='.env' --exclude='.venv' --exclude='work/' --exclude='mlruns/' --exclude='final_presentation.mp4' ./ ../InkCheck-submit/
cd ../InkCheck-submit
git add -A
git commit -m "InkCheck CMPE 297 group submission"
git push origin HEAD:main
```

## Evidence after publishing

Wait for Train and validate InkCheck under Actions. Inspect the uploaded model, tests and tracking database. Preserve the run URL and add the log or screenshot to docs. Check the public app, report, executed notebook and compressed video from a signed-out window. Check that the instructor accepts a hosted CPU workflow for the cloud requirement. Dedicated managed training and language-model evaluation remain unverified.

Submit https://github.com/ShilpaYR/Project-assignment-submission-Group in both Canvas and the class spreadsheet by December 13, 2026 at 11:59 PM Pacific.
