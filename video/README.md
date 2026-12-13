# Presentation production

The included narration uses three generic synthetic voices. It does not represent the team speaking. The assignment calls for every member to present. Replace the voices with each member’s own recording and verify their contributions before submitting.

From the repository root with Python 3.12, install requirements.txt and run the following.

```bash
pip install python-pptx pymupdf pyyaml edge-tts openai reportlab
python -m playwright install chromium
python video/make_video.py
```

Install LibreOffice with soffice on PATH and FFmpeg with libx264, drawtext, subtitles and flite. On a Mac the LibreOffice binary directory is /Applications/LibreOffice.app/Contents/MacOS. Use TTS=edge if the build lacks flite. Set OPENAI_API_KEY for paid OpenAI speech or explicitly select TTS=flite for offline generation. Voices are configured in voices.yaml. The default reuses the bundled browser capture and slides. To recapture after training, set REFRESH=1 and optionally provide APP_URL and ACTIONS_URL. Use a public Actions run URL only after a real job exists.

Edit outline.txt and run python deck/build.py to regenerate both speaker notes and the JSON script. Supply WAV files under video/voices/Shilpa/01.wav through 05.wav, video/voices/Venkata/06.wav through 10.wav and video/voices/Nitish/11.wav through 15.wav. Human recordings determine section length. Synthetic sections use a 61-second target. Caption timings are estimated by character length. Check synchronization and update the opening disclosure when all narration is human.

## YouTube upload

- Title — InkCheck | Handwritten digit review and ML evaluation | SJSU CMPE 297
- Description — An inventory slip review demo covering selective classification, policy retrieval, failure analysis and deployment. Demo https://inkcheck-297.wavysouffle4.chatgpt.site • Source https://github.com/ShilpaYR/Project-assignment-submission-Group
- Upload final_presentation.mp4 with final_presentation.srt. Select Public or Unlisted. Disclose synthetic speech if used.
- Chapters for the synthetic version follow below.

```text
00:00 Problem and benchmark
01:01 Data split
02:02 Baseline and network
03:03 Model tuning
04:04 Errors
05:05 Conflicting evidence
06:06 Routing
07:07 Policy citations
08:08 Retrieval evaluation
09:09 Coverage and risk
10:10 MLflow
11:11 TensorBoard
12:12 Deployment
13:13 Browser recording
14:14 Conclusions
```

After upload, add the actual YouTube link to README.md, docs/supplementary.md and the last slide in deck/build.py. Regenerate the deck and supplementary PDF. Confirm the video opens while signed out.
