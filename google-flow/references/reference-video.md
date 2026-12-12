# Reference video with Depth Map and Omni 1.2 Flash

Follow the [Flow preflight](../SKILL.md#routing-safety--preflight) for authorized source material. Confirm visual style before the first paid run. Avoid defaulting to cartoon swaps for editorial or non-character clips. Run the [prep helper](../scripts/flow_video_prep.py) from the skill directory.

## Prepare the inputs

1. Run `python3 scripts/flow_video_prep.py probe <input.mp4>`. Check `fits_flow_15s` and trim longer clips with `prep` to at most 15 seconds.
2. Run `uv run scripts/flow_video_prep.py depth <input.mp4> -o <depth.mp4>` locally. Depth-Anything-V2 on MPS, CUDA or CPU outputs silent H.264 `yuv420p` with near objects white and far objects black. It preserves blocking and camera motion but loses fine facial and finger detail.
3. Prepare one turnaround per character. A group sheet can lock the framing and suppress cuts. Check the live image cost even if `Nano Banana 2.1` shows zero video credits. Ask the user to confirm any upload rights declaration.

## Attach and preview

1. Upload via Chrome `browser_file_upload`. In the `+` picker choose **Videos** first and attach `<depth.mp4>`. Verify the duration (e.g. `15s` or `15 秒`) in the prompt footer before adding individual sheets from **Images**. Check it again before submitting to avoid an unintended 8-second image-only job.
2. Identify characters by clothing or visual features so they can cross positions. Keep the prompt concise. Use images for faces and outfits only. Follow the video for motion, cuts, framing, lighting and staging.
3. Report the live cost and balance. Within the approved budget, generate one `360p` draft (`x1`, at most 15 seconds). Download and verify the file, restore authorized audio and compare six frames from the matching source segment.

```sh
python3 scripts/flow_video_prep.py remux --video gen.mp4 --audio-from orig.mp4 -o final.mp4
python3 scripts/flow_video_prep.py compare --original orig.mp4 --generated final.mp4 -o compare.png
```

Preview the result and inspect the comparison before spending credits on more clips, `720p` or a `1080p` upscale. Example costs are 20 credits for the draft, 60 for HD and 5 extra for upscaling. Verify each price in the UI.

If `chrome-handoff` is unavailable, report the blocker. Only use an authorized harness with `chrome-handoff`. Never fall back to scrapers.
