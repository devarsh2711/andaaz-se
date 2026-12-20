# Demo video script (target 2:40, hard limit 3:00)

Record the screen at 1080p. Speak slowly. Cut dead time (waiting for Transcribe) in editing.
All footage is you: your hands at the stove and your screen. No one else needs to appear.

| Time | On screen | Say |
|---|---|---|
| 0:00–0:20 | Your hands making chai (5–8 s clip), then title card "Andaaz Se" | "The best winter food at home is cooked andaaz se: thoda sa adrak, do chammach patti, jab tak rang na badle. None of it is written down. So when you're on your own, you can't get it right. Andaaz Se turns the way people talk while cooking into a recipe a first-timer can follow." |
| 0:20–0:35 | App home: type your name in "Who's cooking?", upload your recording | "It's for anyone away from home this winter. To test it, I recorded myself making adrak wali chai, in Hinglish, the way it's made at home." |
| 0:35–0:55 | Progress pills: Saved to S3 → Listening → Writing (speed this up) | "The audio goes to Amazon S3. Amazon Transcribe handles Hindi and English in the same sentence and gives word timestamps. Then a Strands agent on Amazon Bedrock writes the recipe." |
| 0:55–1:20 | Ingredients with "estimate" badges and "[Name] said: do chammach" | "Every home measure, chammach, chutki, andaaz se, goes through a kitchen-measures tool, so the estimates are consistent. The original words stay next to them." |
| 1:20–1:50 | Cook mode: the step with a cue. Click "Hear [name] say it": only that part plays | "Cook mode, one step at a time. The cue tells you when the step is done, and this button plays exactly that part of the recording." |
| 1:50–2:20 | Cut to your clip saying "itna" while holding the ginger. Then the app's question about ginger. Type the answer, Save | "Here's the hard part. I said 'itna adrak' and showed it with my hand. The microphone can't hear that. So instead of guessing, the app asks: how much ginger? You answer once, and it's saved in the recipe." |
| 2:20–2:40 | Architecture diagram from the README | "S3, Transcribe, Strands Agents and Bedrock. One feature, working end to end. Andaaz Se." |

## Checklist before recording

- [ ] Run your recording through the app once beforehand so you know the result is good; record the screen on a second run
- [ ] Browser zoom 110–125% so text is readable
- [ ] Close other tabs and notifications
- [ ] Upload unlisted on YouTube (or as the form asks) and test the link in a private window
